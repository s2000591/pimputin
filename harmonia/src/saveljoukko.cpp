#include "harmonia/saveljoukko.h"

#include <algorithm>
#include <bit>
#include <map>
#include <tuple>
#include <utility>

namespace harmonia {
namespace {
constexpr std::string_view kirjaimet = "CDEFGAB";

std::uint16_t bitti(int numero) noexcept {
    return static_cast<std::uint16_t>(1u << numero);
}

struct Kooste {
    std::uint16_t maski = 0;
    std::optional<Savel> basso;
    std::vector<Savelluokka> kirjoitetut;
};

Kooste kokoa(std::span<const Savel> savelet) {
    Kooste tulos;
    for (const auto& savel : savelet) {
        tulos.maski |= bitti(savel.savelluokka());
        if (!tulos.basso ||
            std::tuple{savel.midi(),savel.diatoninen()} <
            std::tuple{tulos.basso->midi(),tulos.basso->diatoninen()})
            tulos.basso = savel;
        const auto luokka = savel.kirjoitettu_savelluokka();
        if (std::find(tulos.kirjoitetut.begin(),tulos.kirjoitetut.end(),luokka)
            == tulos.kirjoitetut.end())
            tulos.kirjoitetut.push_back(luokka);
    }
    return tulos;
}

std::array<int,6> intervallivektori(std::uint16_t maski) noexcept {
    std::array<int,6> tulos{};
    // Jokainen järjestämätön pari kerran. Esim. 7 puolisäveltä on IC5.
    for (int a=0;a<12;++a) {
        if (!(maski & bitti(a))) continue;
        for (int b=a+1;b<12;++b) {
            if (!(maski & bitti(b))) continue;
            const int ero = b-a;
            const int luokka = std::min(ero,12-ero);
            ++tulos[luokka-1];
        }
    }
    return tulos;
}

struct Sanastorivi {
    std::uint16_t maski;
    Sointu sointu;
    std::vector<Savelluokka> kirjoitetut;
};

// Rakennetaan kerran, ei ulkoista aineistoa tai tilariippuvuutta.
// Järjestys CDEFGAB, etumerkit -2...2, sitten hyväksytty mallijärjestys.
const std::vector<Sanastorivi>& sanasto() {
    static const auto rivit = [] {
        std::vector<Sanastorivi> tulos;
        for (char kirjain : kirjaimet) {
            for (int muunnos=-2;muunnos<=2;++muunnos) {
                const auto perus = *Savelluokka::luo(kirjain,muunnos);
                for (const auto& malli : sointumallit()) {
                    const auto sointu = Sointu::luo(perus,malli.malli);
                    if (!sointu) continue;
                    auto kirjoitetut = sointu->savelluokat();
                    std::uint16_t maski = 0;
                    for (auto savel : kirjoitetut) maski |= bitti(savel.numero());
                    tulos.push_back({maski,*sointu,std::move(kirjoitetut)});
                }
            }
        }
        return tulos;
    }();
    return rivit;
}

std::vector<Sointuehdokas> tunnista(const Kooste& kooste,
                                    const Tunnistusasetukset& asetukset) {
    std::vector<Sointuehdokas> tulos;
    if (!kooste.basso) return tulos;
    const auto basso = kooste.basso->kirjoitettu_savelluokka();
    for (const auto& rivi : sanasto()) {
        // Ylimääräinen sävel ei koskaan kelpaa. Vajaa osuma on erikseen pyydettävä.
        if ((rivi.maski & kooste.maski)!=kooste.maski) continue;
        std::vector<Sointusavel> puuttuvat;
        if (rivi.maski!=kooste.maski) {
            if (!asetukset.salli_vajaat || std::popcount(kooste.maski)<3) continue;
            const auto rakenne=sointumallin_tiedot(rivi.sointu.malli())->savelet();
            bool pakollinen_puuttuu=false;
            for (std::size_t i=0;i<rakenne.size();++i) {
                if (kooste.maski & bitti(rivi.kirjoitetut[i].numero())) continue;
                if (!rakenne[i].poisjatettavissa) { pakollinen_puuttuu=true; break; }
                puuttuvat.push_back(rakenne[i]);
            }
            if (pakollinen_puuttuu) continue;
        }
        const auto sointu = Sointu::luo(rivi.sointu.perus(),rivi.sointu.malli(),basso);
        if (!sointu) continue;
        int poikkeamat = 0;
        for (auto savel : kooste.kirjoitetut)
            if (std::find(rivi.kirjoitetut.begin(),rivi.kirjoitetut.end(),savel)
                == rivi.kirjoitetut.end())
                ++poikkeamat;

        // Kevyt, läpinäkyvä heuristiikka, ei harmoninen funktioanalyysi.
        // Kukin erilainen poikkeava kirjoitusasu -1, pohja bassossa +0.25.
        // Kahdennus tai oktaavialan vaihto ei muuta kirjoitusasun pisteitä.
        Sointuehdokas ehdokas{*sointu,0.0,{},poikkeamat==0,std::move(puuttuvat)};
        // Täydet osumat sijoitetaan erikseen ennen vajaita. Pistemäärä kuvaa
        // saman osumatyypin sisäistä järjestystä, ei todennäköisyyttä.
        if (!ehdokas.puuttuvat.empty()) {
            const double paino=-0.5*static_cast<double>(ehdokas.puuttuvat.size());
            ehdokas.pisteet+=paino;
            ehdokas.perustelut.push_back({"puuttuvat_sointusavelet",paino});
        }
        if (poikkeamat==0) {
            ehdokas.perustelut.push_back({"kirjoitusasu_tasmaa",0.0});
        } else {
            const double paino = -static_cast<double>(poikkeamat);
            ehdokas.pisteet += paino;
            ehdokas.perustelut.push_back({"kirjoitusasun_poikkeama",paino});
        }
        if (basso.numero()==sointu->perus().numero()) {
            ehdokas.pisteet += 0.25;
            ehdokas.perustelut.push_back({"perussavel_bassossa",0.25});
        }
        tulos.push_back(std::move(ehdokas));
    }
    if (asetukset.ryhmittele_enharmoniset) {
        // Vain sama soiva pohja + sama malli. Symmetrisen soinnun eri
        // pohjat ja eri sointumallit säilyvät eri musiikillisina tulkintoina.
        using Avain=std::pair<int,Sointumalli>;
        std::map<Avain,double> parhaat;
        const auto avain=[](const Sointuehdokas& e) {
            return Avain{e.sointu.perus().numero(),e.sointu.malli()};
        };
        for (const auto& e:tulos) {
            const auto [it,uusi]=parhaat.emplace(avain(e),e.pisteet);
            if (!uusi && e.pisteet>it->second) it->second=e.pisteet;
        }
        std::erase_if(tulos,[&](const Sointuehdokas& e) {
            return e.pisteet<parhaat.at(avain(e));
        });
    }
    // Täsmälliset osumat ensin; kummassakin ryhmässä pisteet ja vakaa sanastojärjestys.
    std::stable_sort(tulos.begin(),tulos.end(),[](const auto& a,const auto& b) {
        if (a.puuttuvat.empty()!=b.puuttuvat.empty()) return a.puuttuvat.empty();
        return a.pisteet>b.pisteet;
    });
    return tulos;
}
} // namespace

std::vector<Sointuehdokas> tunnista_sointu(std::span<const Savel> savelet) {
    return tunnista_sointu(savelet,{});
}

std::vector<Sointuehdokas> tunnista_sointu(std::span<const Savel> savelet,
                                         const Tunnistusasetukset& asetukset) {
    return tunnista(kokoa(savelet),asetukset);
}

Saveljoukko analysoi_saveljoukko(std::span<const Savel> savelet) {
    return analysoi_saveljoukko(savelet,{});
}

Saveljoukko analysoi_saveljoukko(std::span<const Savel> savelet,
                                const Tunnistusasetukset& asetukset) {
    const auto kooste = kokoa(savelet);
    return {std::vector<Savel>(savelet.begin(),savelet.end()),
            kooste.maski,kooste.basso,intervallivektori(kooste.maski),
            tunnista(kooste,asetukset)};
}

} // namespace harmonia
