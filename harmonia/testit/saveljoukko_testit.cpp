#include "harmonia/saveljoukko.h"

#include <algorithm>
#include <cstdlib>
#include <initializer_list>
#include <iostream>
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

std::vector<Savel> tee(std::initializer_list<std::string_view> nimet) {
    std::vector<Savel> tulos;
    for (auto nimi : nimet) {
        const auto savel=savel_nimesta(nimi);
        if (!savel) std::abort();
        tulos.push_back(*savel);
    }
    return tulos;
}

const Sointuehdokas* etsi(const std::vector<Sointuehdokas>& lista,
                         std::string_view pohja,Sointumalli malli) {
    for (const auto& e : lista)
        if (e.sointu.perus().nimi()==pohja && e.sointu.malli()==malli) return &e;
    return nullptr;
}

unsigned maski(const Sointu& sointu) {
    unsigned tulos=0;
    for (const auto s : sointu.savelluokat()) tulos |= 1u<<s.numero();
    return tulos;
}
}

int main() {
    using namespace harmonia;
    using M=Sointumalli;
    const auto tyhja=analysoi_saveljoukko({});
    tarkista(tyhja.savelet.empty() && !tyhja.basso && tyhja.savelluokkajoukko==0 &&
        tyhja.vaihtoehdot.empty() && tyhja.intervalliluokat==std::array<int,6>{},"tyhjä joukko");

    const auto klusteri=analysoi_saveljoukko(tee({"D4","C4","Db4"}));
    tarkista(klusteri.savelluokkajoukko==7 && klusteri.intervalliluokat==std::array<int,6>{2,1,0,0,0,0},"klusteri");
    tarkista(klusteri.basso==savel_nimesta("C4") && klusteri.vaihtoehdot.empty(),"nimeämätön sointi");

    const auto kvartit=analysoi_saveljoukko(tee({"C4","F4","Bb4"}));
    tarkista(kvartit.intervalliluokat==std::array<int,6>{0,1,0,0,2,0},"kvarttirakenne");
    const auto cduuri=tee({"G4","E4","C4","C5"});
    const auto duuri=analysoi_saveljoukko(cduuri);
    tarkista(duuri.savelet==cduuri && duuri.intervalliluokat==std::array<int,6>{0,0,1,1,1,0},"duuri ja kahdennus");
    tarkista(!duuri.vaihtoehdot.empty() && duuri.vaihtoehdot.front().sointu.merkki()=="C","duurin paras kirjoitusasu");
    tarkista(duuri.vaihtoehdot==tunnista_sointu(cduuri),"yhtenevät rajapinnat");
    tarkista(tunnista_sointu(tee({"C4","E4"})).empty(),"vajaa osuma ei kelpaa");

    const auto moniselitteinen=tunnista_sointu(tee({"C4","E4","G4","A4"}));
    const auto c6=etsi(moniselitteinen,"C",M::duuri6);
    const auto am7=etsi(moniselitteinen,"A",M::m7);
    tarkista(c6 && am7 && c6->kirjoitusasu_tasmaa && am7->kirjoitusasu_tasmaa &&
        c6->pisteet>am7->pisteet && am7->sointu.merkki()=="Am7/C","C6 ja Am7/C");
    tarkista(moniselitteinen==tunnista_sointu(tee({"A4","C5","G4","E4","C4"})),"järjestys ja kahdennus");
    const auto a_bassossa=tunnista_sointu(tee({"A3","C4","E4","G4"}));
    tarkista(!a_bassossa.empty() && a_bassossa.front().sointu.merkki()=="Am7","alin bassosävel vaikuttaa");

    const auto saksalainen=tunnista_sointu(tee({"Ab3","C4","Eb4","F#4"}));
    const auto ab7=etsi(saksalainen,"Ab",M::dom7);
    tarkista(ab7 && !ab7->kirjoitusasu_tasmaa,"saksalainen seksti ei ole kirjoitettu dominanttiseptimi");
    const auto dominantti=tunnista_sointu(tee({"Ab3","C4","Eb4","Gb4"}));
    const auto d=etsi(dominantti,"Ab",M::dom7);
    tarkista(d && d->kirjoitusasu_tasmaa,"dominanttiseptimin kirjoitusasu");
    const auto molli=tunnista_sointu(tee({"C4","Eb4","Gb4","Bbb4"}));
    const auto dim=etsi(molli,"C",M::dim7);
    tarkista(dim && dim->kirjoitusasu_tasmaa,"vähennetty septimi");
    const auto vieras=tunnista_sointu(tee({"C4","E4","Fb4","G4"}));
    const auto v=etsi(vieras,"C",M::duuri);
    tarkista(v && !v->kirjoitusasu_tasmaa,"enharmoninen kaksoiskirjoitus ei katoa");
    const auto tasabasso=analysoi_saveljoukko(tee({"C4","B#3","E4","G4"}));
    tarkista(tasabasso.basso==savel_nimesta("B#3"),"basson tasatilanne");
    tarkista(tasabasso.vaihtoehdot==tunnista_sointu(tee({"G4","E4","B#3","C4"})),"basson vakaa tasatilanne");

    // Jokainen hyväksytty kirjoitettu sointumalli löytyy täsmällisenä.
    // Samalla lasketaan riippumaton odotettu ehdokasmäärä jokaiselle maskille.
    std::array<int,4096> odotetut{};
    int malleja=0;
    for (char kirjain : std::string_view("CDEFGAB"))
        for (int muunnos=-2;muunnos<=2;++muunnos)
            for (const auto& malli : sointumallit()) {
                const auto perus=*Savelluokka::luo(kirjain,muunnos);
                const auto sointu=Sointu::luo(perus,malli.malli);
                if (!sointu) continue;
                ++odotetut[maski(*sointu)];
                ++malleja;
                std::vector<Savel> syote;
                for (auto n : sointu->savelluokat())
                    syote.push_back(*Savel::luo(n.kirjain(),n.muunnos(),4));
                const auto tulos=tunnista_sointu(syote);
                const auto e=etsi(tulos,perus.nimi(),malli.malli);
                tarkista(e && e->kirjoitusasu_tasmaa,"kaikki mallien kirjoitusasut tunnistuvat");
            }

    // Kaikki 4096 sävelluokkajoukkoa. Vertailulaskenta kiertää 12-sävelistä
    // ympyrää eikä käytä toteutuksen parien min(ero,12-ero)-kaavaa.
    constexpr std::string_view nimet[]={"C4","Db4","D4","Eb4","E4","F4",
        "F#4","G4","Ab4","A4","Bb4","B4"};
    int nimettavia=0;
    for (unsigned joukko=0;joukko<4096;++joukko) {
        std::vector<Savel> savelet;
        for (int p=0;p<12;++p)
            if (joukko & (1u<<p)) savelet.push_back(*savel_nimesta(nimet[p]));
        const auto analyysi=analysoi_saveljoukko(savelet);
        tarkista(analyysi.savelluokkajoukko==joukko && analyysi.savelet==savelet,"maski ja alkuperäiset sävelet");
        std::array<int,6> odotettu{};
        for (int ic=1;ic<=6;++ic)
            for (int p=0;p<12;++p)
                if ((joukko&(1u<<p)) && (joukko&(1u<<((p+ic)%12)))) ++odotettu[ic-1];
        odotettu[5]/=2;
        tarkista(analyysi.intervalliluokat==odotettu,"kaikkien joukkojen vektori");
        const int n=static_cast<int>(savelet.size());
        tarkista(std::accumulate(odotettu.begin(),odotettu.end(),0)==n*(n-1)/2,"parien määrä");
        tarkista(analyysi.vaihtoehdot.size()==static_cast<std::size_t>(odotetut[joukko]),"kaikki ja vain täydet osumat");
        if (!analyysi.vaihtoehdot.empty()) ++nimettavia;
        double edellinen=1000.0;
        for (const auto& e : analyysi.vaihtoehdot) {
            tarkista(maski(e.sointu)==joukko && e.puuttuvat.empty(),"ei vajaita tai ylimääräisiä säveliä");
            tarkista(e.pisteet<=edellinen,"pistejärjestys");
            edellinen=e.pisteet;
            double summa=0.0;
            for (const auto& p : e.perustelut) summa+=p.paino;
            tarkista(summa==e.pisteet,"pisteet perusteltu");
        }
    }
    if (virheita) std::cerr << virheita << " virhettä\n";
    else std::cout << "4096 joukkoa, " << nimettavia << " nimettävää, "
                   << malleja << " kirjoitettua mallia\n";
    return virheita ? 1 : 0;
}
