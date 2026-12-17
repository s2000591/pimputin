#include "harmonia/savellaji.h"

#include <iostream>
#include <string>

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
    using M = Asteikko;
    struct Esimerkki {
        char kirjain;
        int muunnos;
        M asteikko;
        int etumerkit;
        const char* savelet;
    };
    constexpr Esimerkki esimerkit[] = {
        {'C',0,M::duuri,0,"C D E F G A B"},
        {'C',0,M::luonnollinen_molli,-3,"C D Eb F G Ab Bb"},
        {'C',0,M::harmoninen_molli,-3,"C D Eb F G Ab B"},
        {'C',0,M::melodinen_molli,-3,"C D Eb F G A B"},
        {'C',0,M::doorinen,-2,"C D Eb F G A Bb"},
        {'C',0,M::fryyginen,-4,"C Db Eb F G Ab Bb"},
        {'C',0,M::lyydinen,1,"C D E F# G A B"},
        {'C',0,M::miksolyydinen,-1,"C D E F G A Bb"},
        {'C',0,M::lokrinen,-5,"C Db Eb F Gb Ab Bb"},
        {'A',0,M::harmoninen_molli,0,"A B C D E F G#"},
        {'A',0,M::melodinen_molli,0,"A B C D E F# G#"},
        {'F',1,M::duuri,6,"F# G# A# B C# D# E#"},
        {'C',1,M::duuri,7,"C# D# E# F# G# A# B#"},
        {'C',-1,M::duuri,-7,"Cb Db Eb Fb Gb Ab Bb"},
        {'A',1,M::harmoninen_molli,7,"A# B# C# D# E# F# G##"},
        {'A',1,M::melodinen_molli,7,"A# B# C# D# E# F## G##"},
        {'A',-1,M::luonnollinen_molli,-7,"Ab Bb Cb Db Eb Fb Gb"},
        {'A',-1,M::melodinen_molli,-7,"Ab Bb Cb Db Eb F G"},
        {'B',0,M::lokrinen,0,"B C D E F G A"}
    };
    for (const auto& e : esimerkit) {
        const auto perus = Savelluokka::luo(e.kirjain,e.muunnos);
        if (!perus) { tarkista(false,"esimerkin perus"); continue; }
        const auto s = Savellaji::luo(*perus,e.asteikko);
        tarkista(s.has_value(),e.savelet);
        if (!s) continue;
        tarkista(s->etumerkit()==e.etumerkit,e.savelet);
        tarkista(s->perus()==*perus && s->asteikko()==e.asteikko,"kentät");
        std::string nimi;
        for (const auto& n : s->savelluokat()) {
            if (!nimi.empty()) nimi += ' ';
            nimi += n.nimi();
        }
        tarkista(nimi==e.savelet,e.savelet);
    }

    const auto c = Savelluokka::luo('C',0);
    const auto duur = Savellaji::luo(*c,M::duuri);
    if (!duur) return 1;
    tarkista(duur->aste(*savel_nimesta("Eb4"))==Aste{3,-1},"alennettu terssi");
    tarkista(duur->aste(*savel_nimesta("D#4"))==Aste{2,1},"ylennetty sekunti");
    tarkista(duur->aste(*savel_nimesta("B#3"))==Aste{7,1},"enharmonia ei vaihdu");
    tarkista(!duur->sisaltaa(*Savelluokka::luo('B',1)),"B# ei ole C-duurin kirjoitettu jäsen");
    tarkista(duur->sisaltaa(*c),"toonika");
    tarkista(!Savellaji::luo(*Savelluokka::luo('G',1),M::duuri),"kahdeksan ylennystä");
    tarkista(!Savellaji::luo(*Savelluokka::luo('F',-1),M::duuri),"kahdeksan alennusta");
    tarkista(!Savellaji::luo(*c,static_cast<M>(999)),"tuntematon asteikko");

    // Kaikki 35 kirjoitettua perussäveltä kaikilla yhdeksällä asteikolla.
    // Jokaiselle asteikolle on 15 sallittua etumerkintää (-7 ... +7).
    constexpr M moodit[] = {M::duuri,M::luonnollinen_molli,M::harmoninen_molli,
        M::melodinen_molli,M::doorinen,M::fryyginen,M::lyydinen,M::miksolyydinen,M::lokrinen};
    constexpr std::string_view kirjaimet = "CDEFGAB";
    int yhteensa = 0;
    for (M m : moodit) {
        int maara = 0;
        std::array<bool,15> merkinnat{};
        for (char kirjain : kirjaimet) {
            for (int muunnos=-2; muunnos<=2; ++muunnos) {
                const auto perus = Savelluokka::luo(kirjain,muunnos);
                const auto s = Savellaji::luo(*perus,m);
                if (!s) continue;
                ++maara;
                const auto etumerkit=s->etumerkit();
                tarkista(etumerkit>=-7 && etumerkit<=7,"etumerkkiraja");
                if (etumerkit>=-7 && etumerkit<=7) {
                    tarkista(!merkinnat[etumerkit+7],"etumerkintä yksikäsitteinen");
                    merkinnat[etumerkit+7]=true;
                }
                const auto savelet=s->savelluokat();
                tarkista(savelet.front()==*perus,"perussävel");
                for (int i=0;i<7;++i) {
                    tarkista(s->aste(savelet[i])==Aste{i+1,0},"aste");
                    tarkista(s->sisaltaa(savelet[i]),"jäsenyys");
                    for (int j=i+1;j<7;++j)
                        tarkista(savelet[i].numero()!=savelet[j].numero(),"seitsemän soivaa luokkaa");
                }
            }
        }
        tarkista(maara==15,"15 sävellajia per asteikko");
        yhteensa += maara;
    }
    if (virheita) std::cerr << virheita << " virhettä\n";
    else std::cout << yhteensa << " kelvollista sävellajia\n";
    return virheita ? 1 : 0;
}
