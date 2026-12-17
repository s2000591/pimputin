#include "harmonia/sopivat_soinnut.h"

#include <cstdlib>
#include <iostream>
#include <limits>
#include <numeric>

namespace {
using namespace harmonia;
int virheita=0;
void tarkista(bool ehto,std::string_view viesti) {
    if (!ehto) {
        ++virheita;
        if (virheita<=30) std::cerr << viesti << '\n';
    }
}
Murtoluku m(int a,int b=1) {
    const auto x=Murtoluku::luo(a,b);
    if (!x) std::abort();
    return *x;
}
Nuotti n(std::string_view nimi,Murtoluku alku,Murtoluku kesto) {
    const auto savel=savel_nimesta(nimi);
    if (!savel) std::abort();
    const auto nuotti=Nuotti::luo(*savel,alku,kesto,Aani::mel);
    if (!nuotti) std::abort();
    return *nuotti;
}
const Sointuehdotus* etsi(const Sointuehdotukset& tulos,std::string_view merkki) {
    for (const auto& e : tulos.ehdotukset)
        if (e.sointu.merkki()==merkki) return &e;
    return nullptr;
}
}

int main() {
    using namespace harmonia;
    using M=Sointumalli;
    using V=Sointuehdotusvirhe;
    using R=MelodianRooli;
    const auto c=*Savelluokka::luo('C',0);
    const auto duur=Savellaji::luo(c,Asteikko::duuri);
    const std::vector<Nuotti> melodia{
        n("D4",m(0),m(1)), n("E4",m(1),m(2)), n("G4",m(3),m(1)),
        n("F#4",m(4),m(1))
    };
    Tyyli tyyli;
    tyyli.sallitut_mallit=std::vector<M>{M::duuri,M::molli,M::maj7sharp11};
    const auto tulos=sopivat_soinnut(melodia,duur,m(1),m(3),tyyli);
    tarkista(tulos.virhe==V::ei_virhetta && !tulos.ehdotukset.empty(),"kelvollinen kysely");
    const auto* cduuri=etsi(tulos,"C");
    tarkista(cduuri && cduuri->pisteet==1.0,"C sopii koko kohtaan");
    if (cduuri) {
        tarkista(cduuri->roolit.size()==2,"vain kaksi leikkaavaa nuottia");
        if (cduuri->roolit.size()==2) {
            tarkista(cduuri->roolit[0].rooli==R::terssi &&
                cduuri->roolit[0].aikapeitto==m(2),"terssi kaksi neljäsosaa");
            tarkista(cduuri->roolit[1].rooli==R::kvintti &&
                cduuri->roolit[1].aikapeitto==m(1),"kvintti yksi neljäsosa");
        }
    }
    const auto* cm=etsi(tulos,"Cm");
    tarkista(cm && !cm->roolit.empty() && cm->roolit[0].rooli==R::mahdollinen_hajasavel &&
        !cm->roolit[0].sointuaste,"ei automaattista hajasäveltyyppiä");
    const auto* lyydinen=etsi(tulos,"Cmaj7#11");
    tarkista(lyydinen && lyydinen->pisteet==0.75,"sävelasteikon ulkopuolinen F#");

    const auto vapaa=sopivat_soinnut(melodia,std::nullopt,m(1),m(3),tyyli);
    const auto* vl=etsi(vapaa,"Cmaj7#11");
    tarkista(vl && vl->pisteet==1.0 && vl->perustelut.size()==1,"ei tonaalista oletusta");
    Sointurajoitteet rajoite;
    rajoite.vain_diatoniset=true;
    const auto diatoniset=sopivat_soinnut(melodia,duur,m(1),m(3),tyyli,rajoite);
    tarkista(etsi(diatoniset,"C") && !etsi(diatoniset,"Cm") &&
        !etsi(diatoniset,"Cmaj7#11"),"tiukka diatonisuus");
    tarkista(sopivat_soinnut(melodia,std::nullopt,m(1),m(3),tyyli,rajoite).virhe==
        V::savellaji_puuttuu,"ei hiljaista sävellajia");
    rajoite.vain_diatoniset=false;
    rajoite.perus=c;
    const auto rajattu=sopivat_soinnut(melodia,duur,m(1),m(3),tyyli,rajoite);
    tarkista(rajattu.ehdotukset.size()==3,"kirjoitettu pohjarajoitus");

    const std::vector<Nuotti> erityiset{
        n("Gb4",m(0),m(1)),n("F#4",m(1),m(1)),n("E4",m(2),m(1))
    };
    const auto e=sopivat_soinnut(erityiset,std::nullopt,m(1,2),m(2),tyyli,rajoite);
    const auto* l=etsi(e,"Cmaj7#11");
    tarkista(l && l->roolit.size()==3,"osittaiset aikapeitot");
    if (l && l->roolit.size()==3) {
        tarkista(l->roolit[0].aikapeitto==m(1,2) && l->roolit[0].sointuaste==11 &&
            !l->roolit[0].kirjoitusasu_tasmaa,"enharmoninen #11");
        tarkista(l->roolit[1].kirjoitusasu_tasmaa && l->roolit[1].rooli==R::lisasavel,"kirjoitettu #11");
        tarkista(l->roolit[2].aikapeitto==m(1,2),"loppurajan leikkaus");
        tarkista(l->pisteet==0.875,"keston suhteellinen painotus");
    }
    Tyyli toinen=tyyli;
    toinen.sointusavel=2.0;
    toinen.savellajin_ulkopuolinen=0.0;
    const auto toinen_tulos=sopivat_soinnut(melodia,duur,m(1),m(3),toinen,rajoite);
    const auto* uusi=etsi(toinen_tulos,"C");
    tarkista(uusi && uusi->pisteet==2.0,"tyyli on dataa");
    Tyyli kaikki;
    const auto laaja=sopivat_soinnut(melodia,duur,m(1),m(3),kaikki);
    std::size_t odotettu=0;
    for (char kirjain : std::string_view("CDEFGAB"))
        for (int etumerkki=-2;etumerkki<=2;++etumerkki)
            for (const auto& malli : sointumallit())
                if (Sointu::luo(*Savelluokka::luo(kirjain,etumerkki),malli.malli)) ++odotettu;
    tarkista(laaja.ehdotukset.size()==odotettu,"kaikki tuetut mallit");
    double edellinen=10000.0;
    for (const auto& ehdotus : laaja.ehdotukset) {
        tarkista(ehdotus.pisteet<=edellinen,"vakaa pistejärjestys");
        edellinen=ehdotus.pisteet;
        double summa=0;
        for (const auto& p : ehdotus.perustelut) summa+=p.paino;
        tarkista(summa==ehdotus.pisteet,"pisteet selitetty");
        tarkista(ehdotus.roolit.size()==2,"kaikki leikkaavat nuotit");
    }
    tarkista(laaja.ehdotukset==sopivat_soinnut(melodia,duur,m(1),m(3),kaikki).ehdotukset,"determinismi");
    tarkista(sopivat_soinnut(melodia,duur,m(5),m(1),kaikki).ehdotukset.empty(),"tauko");
    tarkista(sopivat_soinnut(melodia,duur,m(-1),m(1),kaikki).virhe==V::virheellinen_aika,"negatiivinen alku");
    tarkista(sopivat_soinnut(melodia,duur,m(0),m(0),kaikki).virhe==V::virheellinen_aika,"nollakesto");
    tarkista(sopivat_soinnut(melodia,duur,m(std::numeric_limits<int>::max()),m(1),kaikki).virhe==
        V::virheellinen_aika,"loppu ylivuotaisi");
    Tyyli tyhja;
    tyhja.sallitut_mallit=std::vector<M>{};
    tarkista(sopivat_soinnut(melodia,duur,m(1),m(3),tyhja).ehdotukset.empty(),"ei sallittuja malleja");
    tyhja.sallitut_mallit=std::vector<M>{static_cast<M>(999)};
    tarkista(sopivat_soinnut(melodia,duur,m(1),m(3),tyhja).virhe==V::virheellinen_tyyli,"tuntematon malli");
    kaikki.sointusavel=std::numeric_limits<double>::quiet_NaN();
    tarkista(sopivat_soinnut(melodia,duur,m(1),m(3),kaikki).virhe==V::virheellinen_tyyli,"NaN paino");
    kaikki.sointusavel=1001;
    tarkista(sopivat_soinnut(melodia,duur,m(1),m(3),kaikki).virhe==V::virheellinen_tyyli,"painon raja");

    // Molemmat aikavälit esityskelpoisia, mutta niiden leikkaus ei mahdu.
    const std::vector<Nuotti> vaikea{n("C4",m(1,50000),m(1))};
    const auto overflow=sopivat_soinnut(vaikea,duur,m(0),m(1,50001),tyyli);
    // Tässä järjestyksessä ei leikkausta: testataan sitten todellinen leikkaus.
    tarkista(overflow.virhe==V::ei_virhetta && overflow.ehdotukset.empty(),"erilliset aikavälit");
    tarkista(sopivat_soinnut(vaikea,duur,m(0),m(1,49999),tyyli).virhe==
        V::aikapeitto_ei_mahdu,"leikkauksen nimittäjä ei mahdu");

    if (virheita) std::cerr << virheita << " virhettä\n";
    return virheita ? 1 : 0;
}
