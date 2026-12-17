#include "harmonia/nuotti.h"

#include <cstdlib>
#include <iostream>
#include <limits>

using harmonia::Murtoluku;

namespace {
int virheita = 0;
void tarkista(bool ehto, std::string_view viesti) {
    if (!ehto) {
        ++virheita;
        if (virheita <= 30) std::cerr << viesti << '\n';
    }
}

// Vain testin tunnetuille kelvollisille arvoille.
Murtoluku m(std::int64_t a, std::int64_t b = 1) {
    const auto tulos = Murtoluku::luo(a, b);
    if (!tulos) {
        std::cerr << "Testiarvo ei kelpaa\n";
        std::abort();
    }
    return *tulos;
}
}

int main() {
    using namespace harmonia;
    constexpr auto max32 = std::numeric_limits<std::int32_t>::max();
    constexpr auto min32 = std::numeric_limits<std::int32_t>::min();
    constexpr auto min64 = std::numeric_limits<std::int64_t>::min();
    constexpr auto max64 = std::numeric_limits<std::int64_t>::max();

    tarkista(m(2,6)==m(1,3),"supistus");
    tarkista(m(1,-3)==m(-1,3),"nimittäjän merkki");
    tarkista(m(-2,-6)==m(1,3),"kaksi miinusta");
    tarkista(m(0,min64)==Murtoluku{},"kanoninen nolla");
    tarkista(m(min64,min64)==m(1),"INT64_MIN supistuu");
    tarkista(m(min64,4294967296LL)==m(min32),"äärimmäinen osoittaja supistuu");
    tarkista(!Murtoluku::luo(1,0) && !Murtoluku::luo(0,0),"nollanimittäjä");
    tarkista(!Murtoluku::luo(1,min64),"nimittäjä liian suuri");
    tarkista(!Murtoluku::luo(min64,1),"osoittaja liian pieni");
    tarkista(!Murtoluku::luo(max64,1),"osoittaja liian suuri");
    tarkista(!Murtoluku::luo(min32,-1),"merkin vaihto ylivuotaisi");
    tarkista(m(max32).lisaa(m(1))==std::nullopt,"yhteenlaskun ylivuoto");
    tarkista(m(min32).vahenna(m(1))==std::nullopt,"vähennyksen alivuoto");
    tarkista(m(1,max32).lisaa(m(1,max32-1))==std::nullopt,"nimittäjän ylivuoto");
    tarkista(m(min32,max32).vahenna(m(min32,max32))==m(0),"äärilukujen erotus");
    tarkista(m(max32,max32-1).lisaa(m(-max32,max32-1))==m(0),"supistuva välitulos");
    tarkista(m(1,3).lisaa(m(1,3))->lisaa(m(1,3))==m(1),"kolme triolia");
    tarkista(m(1,3).lisaa(m(1,6))==m(1,2),"eri nimittäjät");
    tarkista(m(1,3).vahenna(m(1,2))==m(-1,6),"negatiivinen erotus");
    tarkista(m(-1,3)<m(0) && m(1,3)<m(1,2),"järjestys");
    tarkista(m(max32,max32-1)>m(1),"tarkka vertailu lähellä ykköstä");

    for (const auto* s : {"0","1","-1","3/2","-1/3","2147483647","-2147483648","1/2147483647"}) {
        const auto arvo=Murtoluku::tekstista(s);
        tarkista(arvo.has_value() && arvo->teksti()==s,"tekstikierros");
    }
    for (const auto* s : {"","/","1/","/2","1/0","0/2","2/4","1/1","1/-2",
                          "+1","01","-0"," 1","1 ","1/2/3","1.5","999999999999999999999"})
        tarkista(!Murtoluku::tekstista(s),"virheellinen teksti");

    // Pienet murtoluvut: laskut ja järjestys riippumattomalla ristitulolla.
    for (int a=-5;a<=5;++a) for (int b=1;b<=8;++b)
        for (int c=-5;c<=5;++c) for (int d=1;d<=8;++d) {
            const auto x=m(a,b), y=m(c,d);
            tarkista(x.lisaa(y)==m(a*d+c*b,b*d),"summa");
            tarkista(x.vahenna(y)==m(a*d-c*b,b*d),"erotus");
            tarkista((x<y)==(a*d<c*b),"ristitulovertailu");
            tarkista(Murtoluku::tekstista(x.teksti())==x,"tekstikierros");
        }

    const auto savel=savel_nimesta("Bb4");
    if (!savel) return 1;
    const auto n=Nuotti::luo(*savel,m(1,3),m(2,3),Aani::mel);
    tarkista(n.has_value(),"kelvollinen nuotti");
    if (n) {
        tarkista(n->savel()==*savel && n->aani()==Aani::mel,"kentät");
        tarkista(n->alku()==m(1,3) && n->kesto()==m(2,3) && n->loppu()==m(1),"ajat");
        tarkista(!n->soi(m(0)) && n->soi(m(1,3)) && n->soi(m(2,3)) && !n->soi(m(1)),"puoliksi avoin");
        tarkista(n->leikkaa(m(0),m(1,2)),"osittainen leikkaus");
        tarkista(n->leikkaa(m(1,3),m(1)),"sama aikaväli");
        tarkista(n->leikkaa(m(1,2),m(2,3)),"sisäinen leikkaus");
        tarkista(!n->leikkaa(m(0),m(1,3)) && !n->leikkaa(m(1),m(2)),"vain koskettavat");
        tarkista(!n->leikkaa(m(1,2),m(1,2)) && !n->leikkaa(m(1),m(0)),"tyhjä tai käänteinen");
    }
    for (auto aani : {Aani::S,Aani::A,Aani::T,Aani::B,Aani::mel})
        tarkista(Nuotti::luo(*savel,m(0),m(1),aani).has_value(),"kaikki äänet");
    tarkista(!Nuotti::luo(*savel,m(-1),m(1),Aani::S),"negatiivinen alku");
    tarkista(!Nuotti::luo(*savel,m(0),m(0),Aani::S),"nollakesto");
    tarkista(!Nuotti::luo(*savel,m(0),m(-1),Aani::S),"negatiivinen kesto");
    tarkista(!Nuotti::luo(*savel,m(max32),m(1),Aani::S),"loppuaika ylivuotaisi");
    tarkista(!Nuotti::luo(*savel,m(0),m(1),static_cast<Aani>(999)),"tuntematon ääni");

    if (virheita) std::cerr << virheita << " virhettä\n";
    return virheita ? 1 : 0;
}
