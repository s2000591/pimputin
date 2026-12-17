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
                        tyyli.mahdollinen_hajasavel,tyyli.savellajin_ulkopuolinen,
                        tyyli.monimutkaisuus,tyyli.melodian_ulkopuolinen_sointusavel})
        if (!std::isfinite(paino) || std::abs(paino)>1000.0) return false;
    if (tyyli.sallitut_mallit)
        for (auto malli : *tyyli.sallitut_mallit)
            if (!sointumallin_tiedot(malli)) return false;
    for (const auto& [malli,paino] : tyyli.mallipainot)
        if (!sointumallin_tiedot(malli) || !std::isfinite(paino) || std::abs(paino)>1000.0)
            return false;
    return true;
}

double lukuna(Murtoluku arvo) noexcept {
    return static_cast<double>(arvo.osoittaja())/arvo.nimittaja();
}

// Summataan saman roolin tarkat kestot ensin. Jos supistettu summa ei
// mahdu Murtolukuun (esim. suuret keskenään jaottomat nimittäjät), käytetään
// kompensoitua liukulukusummaa. Järjestys on aina sama, ei syötteen järjestys.
double osuus(std::vector<Murtoluku>& kestot,Murtoluku kyselykesto) {
    std::sort(kestot.begin(),kestot.end());
    Murtoluku summa;
    bool tarkka=true;
    for (const auto& kesto:kestot) {
        const auto uusi=summa.lisaa(kesto);
        if (!uusi) { tarkka=false; break; }
        summa=*uusi;
    }
    const double aika=lukuna(kyselykesto);
    if (tarkka) return lukuna(summa)/aika;
    double arvo=0, korjaus=0;
    for (const auto& kesto:kestot) {
        const double lisays=lukuna(kesto)/aika-korjaus;
        const double uusi=arvo+lisays;
        korjaus=(uusi-arvo)-lisays;
        arvo=uusi;
    }
    return arvo;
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
    if (rajoitteet.vahimmaispisteet && !std::isfinite(*rajoitteet.vahimmaispisteet))
        return {V::virheelliset_rajoitteet,{}};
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
    // Säveljoukko muodostetaan vain kyselyvälin kanssa leikkaavista nuoteista.
    std::array<bool,12> melodian_luokat{};
    for (const auto& peitto : peitot)
        melodian_luokat[static_cast<std::size_t>(peitto.nuotti.savel().savelluokka())]=true;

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
                std::vector<Murtoluku> sopivat_kestot, enharmoniset_kestot, muut_kestot;
                for (const auto& peitto : peitot) {
                    const auto rooli=arvioi(peitto,*sointu,savelet);
                    if (!rooli.sointuaste) muut_kestot.push_back(peitto.kesto);
                    else if (rooli.kirjoitusasu_tasmaa) sopivat_kestot.push_back(peitto.kesto);
                    else enharmoniset_kestot.push_back(peitto.kesto);
                    ehdotus.roolit.push_back(rooli);
                }
                const double sopivat=osuus(sopivat_kestot,kesto);
                const double enharmoniset=osuus(enharmoniset_kestot,kesto);
                const double muut=osuus(muut_kestot,kesto);
                // Samanaikaiset nuotit arvioidaan erikseen; osuuksien summa
                // voi olla yli 1. Taukoa ei täytetä tekaistuilla nuoteilla.
                if (sopivat>0.0) lisaa_perustelu(ehdotus,"sointusavel",sopivat*tyyli.sointusavel);
                if (enharmoniset>0.0) lisaa_perustelu(ehdotus,"enharmoninen_sointusavel",
                                                     enharmoniset*tyyli.enharmoninen_sointusavel);
                if (muut>0.0) lisaa_perustelu(ehdotus,"mahdollinen_hajasavel",
                                              muut*tyyli.mahdollinen_hajasavel);
                if (ulkopuolisia>0) lisaa_perustelu(ehdotus,"savellajin_ulkopuolinen",
                                                   ulkopuolisia*tyyli.savellajin_ulkopuolinen);
                if (rajoitteet.vaadi_sointusavel && sopivat==0.0 && enharmoniset==0.0) continue;
                const int lisat=std::max(0,static_cast<int>(savelet.size())-3);
                if (lisat && tyyli.monimutkaisuus!=0.0)
                    lisaa_perustelu(ehdotus,"monimutkaisuus",lisat*tyyli.monimutkaisuus);
                int melodian_ulkopuolisia=0;
                for (auto savel : savelet)
                    if (!melodian_luokat[static_cast<std::size_t>(savel.numero())]) ++melodian_ulkopuolisia;
                if (melodian_ulkopuolisia && tyyli.melodian_ulkopuolinen_sointusavel!=0.0)
                    lisaa_perustelu(ehdotus,"melodian_ulkopuolinen_sointusavel",
                                     melodian_ulkopuolisia*tyyli.melodian_ulkopuolinen_sointusavel);
                const auto paino=tyyli.mallipainot.find(malli.malli);
                if (paino!=tyyli.mallipainot.end() && paino->second!=0.0)
                    lisaa_perustelu(ehdotus,"mallipaino",paino->second);
                if (rajoitteet.vahimmaispisteet && ehdotus.pisteet<*rajoitteet.vahimmaispisteet) continue;
                tulos.ehdotukset.push_back(std::move(ehdotus));
            }
        }
    }
    // Sama järjestys kuin tunnistuksessa: CDEFGAB, etumerkki, mallijärjestys.
    std::stable_sort(tulos.ehdotukset.begin(),tulos.ehdotukset.end(),
        [](const auto& a,const auto& b){ return a.pisteet>b.pisteet; });
    if (rajoitteet.enintaan && tulos.ehdotukset.size()>*rajoitteet.enintaan) {
        // Sointuehdotus ei ole oletusrakennettava; poistetaan vain häntä.
        tulos.ehdotukset.erase(tulos.ehdotukset.begin()+
            static_cast<std::ptrdiff_t>(*rajoitteet.enintaan),tulos.ehdotukset.end());
    }
    return tulos;
}

} // namespace harmonia
