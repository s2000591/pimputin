#include "harmonia/sopivat_soinnut.h"

#include <algorithm>
#include <cmath>
#include <utility>

namespace harmonia {
namespace {
constexpr std::string_view kirjaimet = "CDEFGAB";

bool kelvollinen(const Tyyli& tyyli) {
    // Rajataan painot, jotta myös virheelliset syötteet käsitellään selkeästi.
    for (double paino : {tyyli.sointusavel,tyyli.enharmoninen_sointusavel,
                        tyyli.mahdollinen_hajasavel,tyyli.savellajin_ulkopuolinen})
        if (!std::isfinite(paino) || std::abs(paino)>1000.0) return false;
    if (tyyli.sallitut_mallit)
        for (auto malli : *tyyli.sallitut_mallit)
            if (!sointumallin_tiedot(malli)) return false;
    return true;
}

double lukuna(Murtoluku arvo) noexcept {
    return static_cast<double>(arvo.osoittaja())/arvo.nimittaja();
}

struct Peitto {
    Nuotti nuotti;
    Murtoluku kesto;
};

NuotinRooli arvioi(const Peitto& peitto, const Sointu& sointu,
                    const std::vector<Savelluokka>& savelet) {
    const auto luokka=peitto.nuotti.savel().kirjoitettu_savelluokka();
    const auto rakenne=sointumallin_tiedot(sointu.malli())->savelet();
    for (std::size_t i=0;i<savelet.size();++i) {
        if (savelet[i].numero()!=luokka.numero()) continue;
        const int aste=rakenne[i].aste;
        auto rooli=MelodianRooli::lisasavel;
        if (aste==1) rooli=MelodianRooli::pohja;
        if (aste==3) rooli=MelodianRooli::terssi;
        if (aste==5) rooli=MelodianRooli::kvintti;
        return {peitto.nuotti,peitto.kesto,rooli,aste,savelet[i]==luokka};
    }
    return {peitto.nuotti,peitto.kesto,MelodianRooli::mahdollinen_hajasavel,
            std::nullopt,false};
}

void lisaa_perustelu(Sointuehdotus& ehdotus, std::string tekija, double paino) {
    ehdotus.pisteet+=paino;
    ehdotus.perustelut.push_back({std::move(tekija),paino});
}
}

Sointuehdotukset sopivat_soinnut(std::span<const Nuotti> melodia,
    std::optional<Savellaji> savellaji, Murtoluku alku, Murtoluku kesto,
    const Tyyli& tyyli, const Sointurajoitteet& rajoitteet) {
    using V=Sointuehdotusvirhe;
    if (alku<Murtoluku{} || kesto<=Murtoluku{}) return {V::virheellinen_aika,{}};
    const auto loppu=alku.lisaa(kesto);
    if (!loppu) return {V::virheellinen_aika,{}};
    if (!kelvollinen(tyyli)) return {V::virheellinen_tyyli,{}};
    if (rajoitteet.vain_diatoniset && !savellaji) return {V::savellaji_puuttuu,{}};

    std::vector<Peitto> peitot;
    for (const auto& nuotti : melodia) {
        if (!nuotti.leikkaa(alku,*loppu)) continue;
        const auto peitto=std::min(nuotti.loppu(),*loppu).vahenna(
                          std::max(nuotti.alku(),alku));
        if (!peitto) return {V::aikapeitto_ei_mahdu,{}};
        peitot.push_back({nuotti,*peitto});
    }
    Sointuehdotukset tulos;
    if (peitot.empty()) return tulos;
    const double aika=lukuna(kesto);

    for (char kirjain : kirjaimet) {
        for (int muunnos=-2;muunnos<=2;++muunnos) {
            const auto perus=*Savelluokka::luo(kirjain,muunnos);
            if (rajoitteet.perus && perus!=*rajoitteet.perus) continue;
            for (const auto& malli : sointumallit()) {
                if (tyyli.sallitut_mallit &&
                    std::find(tyyli.sallitut_mallit->begin(),tyyli.sallitut_mallit->end(),
                              malli.malli)==tyyli.sallitut_mallit->end()) continue;
                const auto sointu=Sointu::luo(perus,malli.malli);
                if (!sointu) continue;
                const auto savelet=sointu->savelluokat();
                int ulkopuolisia=0;
                if (savellaji)
                    for (auto savel : savelet)
                        if (!savellaji->sisaltaa(savel)) ++ulkopuolisia;
                if (rajoitteet.vain_diatoniset && ulkopuolisia!=0) continue;

                Sointuehdotus ehdotus{*sointu,0.0,{},{}};
                double sopivat=0.0, enharmoniset=0.0, muut=0.0;
                for (const auto& peitto : peitot) {
                    const auto rooli=arvioi(peitto,*sointu,savelet);
                    const double osuus=lukuna(peitto.kesto)/aika;
                    if (!rooli.sointuaste) muut+=osuus;
                    else if (rooli.kirjoitusasu_tasmaa) sopivat+=osuus;
                    else enharmoniset+=osuus;
                    ehdotus.roolit.push_back(rooli);
                }
                // Samanaikaiset nuotit arvioidaan erikseen; osuuksien summa
                // voi olla yli 1. Taukoa ei täytetä tekaistuilla nuoteilla.
                if (sopivat>0.0) lisaa_perustelu(ehdotus,"sointusavel",sopivat*tyyli.sointusavel);
                if (enharmoniset>0.0) lisaa_perustelu(ehdotus,"enharmoninen_sointusavel",
                                                     enharmoniset*tyyli.enharmoninen_sointusavel);
                if (muut>0.0) lisaa_perustelu(ehdotus,"mahdollinen_hajasavel",
                                              muut*tyyli.mahdollinen_hajasavel);
                if (ulkopuolisia>0) lisaa_perustelu(ehdotus,"savellajin_ulkopuolinen",
                                                   ulkopuolisia*tyyli.savellajin_ulkopuolinen);
                tulos.ehdotukset.push_back(std::move(ehdotus));
            }
        }
    }
    // Sama järjestys kuin tunnistuksessa: CDEFGAB, etumerkki, mallijärjestys.
    std::stable_sort(tulos.ehdotukset.begin(),tulos.ehdotukset.end(),
        [](const auto& a,const auto& b){ return a.pisteet>b.pisteet; });
    return tulos;
}

} // namespace harmonia
