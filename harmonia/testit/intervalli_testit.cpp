#include "harmonia/intervalli.h"

#include <iostream>
#include <limits>
#include <vector>

namespace {
int virheita = 0;
void tarkista(bool ehto, std::string_view viesti) {
    if (!ehto) {
        ++virheita;
        if (virheita <= 30) std::cerr << viesti << '\n';
    }
}
}

int main() {
    using namespace harmonia;
    using L = Intervallilaatu;
    using K = Konsonanssi;
    struct Esimerkki {
        const char* alku;
        const char* loppu;
        int askel, puolisavelet, asteet, poikkeama, kertaluku;
        L laatu;
        K konsonanssi;
    };
    const Esimerkki esimerkit[] = {
        {"C4","C4",0,0,1,0,0,L::puhdas,K::taydellinen},
        {"C4","C#4",0,1,1,1,1,L::ylinouseva,K::dissonanssi},
        {"C#4","Cb4",0,-2,1,2,2,L::ylinouseva,K::dissonanssi},
        {"C4","Db4",1,1,2,-1,0,L::pieni,K::dissonanssi},
        {"C4","D4",1,2,2,0,0,L::suuri,K::dissonanssi},
        {"C4","Eb4",2,3,3,-1,0,L::pieni,K::epataydellinen},
        {"C4","E4",2,4,3,0,0,L::suuri,K::epataydellinen},
        {"C4","F4",3,5,4,0,0,L::puhdas,K::taydellinen},
        {"C4","F#4",3,6,4,1,1,L::ylinouseva,K::dissonanssi},
        {"C4","Gb4",4,6,5,-1,1,L::vahennetty,K::dissonanssi},
        {"C4","G4",4,7,5,0,0,L::puhdas,K::taydellinen},
        {"C4","Ab4",5,8,6,-1,0,L::pieni,K::epataydellinen},
        {"C4","A4",5,9,6,0,0,L::suuri,K::epataydellinen},
        {"C4","Bb4",6,10,7,-1,0,L::pieni,K::dissonanssi},
        {"C4","B4",6,11,7,0,0,L::suuri,K::dissonanssi},
        {"C4","C5",7,12,8,0,0,L::puhdas,K::taydellinen},
        {"C4","D5",8,14,9,0,0,L::suuri,K::dissonanssi},
        {"C4","Eb5",9,15,10,-1,0,L::pieni,K::epataydellinen},
        {"C4","F#5",10,18,11,1,1,L::ylinouseva,K::dissonanssi},
        {"C4","C6",14,24,15,0,0,L::puhdas,K::taydellinen},
        {"C4","G3",-3,-5,4,0,0,L::puhdas,K::taydellinen},
        {"C4","B#3",-1,0,2,-2,1,L::vahennetty,K::dissonanssi},
        {"B#3","Cb4",1,-1,2,-3,2,L::vahennetty,K::dissonanssi},
        {"B##3","Cbb4",1,-3,2,-5,4,L::vahennetty,K::dissonanssi},
        {"Cb4","F#4",3,7,4,2,2,L::ylinouseva,K::dissonanssi},
        {"C4","Gbb4",4,5,5,-2,2,L::vahennetty,K::dissonanssi},
        {"C-1","G9",74,127,75,0,0,L::puhdas,K::taydellinen}
    };
    for (const auto& e : esimerkit) {
        const auto a = savel_nimesta(e.alku), b = savel_nimesta(e.loppu);
        tarkista(a.has_value() && b.has_value(), "esimerkin jasennys");
        if (!a || !b) continue;
        const auto i = Intervalli::valilla(*a,*b);
        tarkista(Intervalli::luo(e.askel,e.puolisavelet)==i,"intervallin luonti erotuksista");
        tarkista(i.askelero()==e.askel && i.puolisavelet()==e.puolisavelet, e.loppu);
        tarkista(i.asteet()==e.asteet && i.poikkeama()==e.poikkeama, e.loppu);
        tarkista(i.laatu()==e.laatu && i.kertaluku()==e.kertaluku, e.loppu);
        tarkista(i.perinteinen_konsonanssi()==e.konsonanssi, e.loppu);
        tarkista(transponoi(*a,i)==b, "transponointi esimerkissa");
        const auto kaanteinen = Intervalli::valilla(*b,*a);
        tarkista(kaanteinen.laatu()==i.laatu() && kaanteinen.kertaluku()==i.kertaluku(), "kaanteinen laatu");
    }
    const auto c = savel_nimesta("C4");
    if (!c) return 1;
    tarkista(transponoi(*c,3,6)==savel_nimesta("F#4"), "ylinouseva kvartti");
    tarkista(transponoi(*c,4,6)==savel_nimesta("Gb4"), "vahennetty kvintti");
    tarkista(transponoi(*c,2,3)==savel_nimesta("Eb4"), "pieni terssi");
    tarkista(Intervalli::valilla(*c,*savel_nimesta("Eb4")).nimi()=="pieni terssi", "nimi");
    tarkista(Intervalli::valilla(*c,*savel_nimesta("Gb4")).nimi()=="vähennetty kvintti", "nimi");
    tarkista(!transponoi(*c,0,3), "kolminkertainen ylennys");
    tarkista(!transponoi(*c,0,-3), "kolminkertainen alennus");
    tarkista(!transponoi(*c,std::numeric_limits<int>::max(),0), "askel ylivuoto");
    tarkista(!transponoi(*c,std::numeric_limits<int>::min(),0), "askel alivuoto");
    tarkista(!transponoi(*c,0,std::numeric_limits<int>::max()), "midi ylivuoto");
    tarkista(!transponoi(*c,0,std::numeric_limits<int>::min()), "midi alivuoto");
    tarkista(!transponoi(*savel_nimesta("C-1"),-1,-1), "MIDI alaraja");
    tarkista(!transponoi(*savel_nimesta("G9"),1,1), "MIDI ylaraja");

    tarkista(!Intervalli::luo(0,5) && !Intervalli::luo(1,127),"mahdottomat erotukset");
    tarkista(!Intervalli::luo(std::numeric_limits<int>::min(),0),"luonnin alaraja");
    tarkista(!Intervalli::luo(0,std::numeric_limits<int>::max()),"luonnin ylaraja");

    // Jokainen kelvollinen kirjoitusasu ja jokainen järjestetty sävelpari.
    std::vector<Savel> savelet;
    for (char kirjain : std::string_view("CDEFGAB"))
        for (int muunnos=-2; muunnos<=2; ++muunnos)
            for (int oktaavi=-2; oktaavi<=9; ++oktaavi)
                if (auto s=Savel::luo(kirjain,muunnos,oktaavi)) savelet.push_back(*s);
    tarkista(!savelet.empty(), "testiaineisto");
    for (const auto& a : savelet) {
        for (const auto& b : savelet) {
            const auto i=Intervalli::valilla(a,b);
            const auto j=Intervalli::valilla(b,a);
            tarkista(i.askelero()==-j.askelero() && i.puolisavelet()==-j.puolisavelet(), "erotusten antisymmetria");
            tarkista(i.laatu()==j.laatu() && i.poikkeama()==j.poikkeama(), "laadun symmetria");
            tarkista(transponoi(a,i)==b && transponoi(b,j)==a, "kaikki parit transponoituvat");
        }
    }
    if (virheita) std::cerr << virheita << " virhetta\n";
    else std::cout << savelet.size() << " kirjoitusasua, " << savelet.size()*savelet.size() << " jarjestettya paria\n";
    return virheita ? 1 : 0;
}
