#include "harmonia/sointu.h"

#include <iostream>
#include <set>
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
    using M = Sointumalli;
    using L = Sointulaatu;
    struct Esimerkki { M malli; const char* merkki; const char* savelet; };
    constexpr Esimerkki esimerkit[] = {
        {M::kvintti,"C5","C G"},
        {M::duuri,"C","C E G"},
        {M::molli,"Cm","C Eb G"},
        {M::dim,"Cdim","C Eb Gb"},
        {M::aug,"Caug","C E G#"},
        {M::sus2,"Csus2","C D G"},
        {M::sus4,"Csus4","C F G"},
        {M::duuri6,"C6","C E G A"},
        {M::molli6,"Cm6","C Eb G A"},
        {M::dom7,"C7","C E G Bb"},
        {M::maj7,"Cmaj7","C E G B"},
        {M::m7,"Cm7","C Eb G Bb"},
        {M::mMaj7,"CmMaj7","C Eb G B"},
        {M::m7b5,"Cm7b5","C Eb Gb Bb"},
        {M::dim7,"Cdim7","C Eb Gb Bbb"},
        {M::aug7,"Caug7","C E G# Bb"},
        {M::augMaj7,"CaugMaj7","C E G# B"},
        {M::dom7sus4,"C7sus4","C F G Bb"},
        {M::add9,"Cadd9","C E G D"},
        {M::madd9,"Cmadd9","C Eb G D"},
        {M::duuri69,"C6/9","C E G A D"},
        {M::dom9,"C9","C E G Bb D"},
        {M::maj9,"Cmaj9","C E G B D"},
        {M::m9,"Cm9","C Eb G Bb D"},
        {M::dom7b9,"C7b9","C E G Bb Db"},
        {M::dom7sharp9,"C7#9","C E G Bb D#"},
        {M::dom11,"C11","C E G Bb D F"},
        {M::dom13,"C13","C E G Bb D F A"},
        {M::maj7sharp11,"Cmaj7#11","C E G B F#"},
        {M::m11,"Cm11","C Eb G Bb D F"}
    };
    const auto c=*Savelluokka::luo('C',0);
    const auto a=*Savelluokka::luo('A',0);
    const auto g=*Savelluokka::luo('G',0);
    const auto e=*Savelluokka::luo('E',0);
    const auto f=*Savelluokka::luo('F',0);
    tarkista(sointumallit().size()==30,"sanaston koko");
    std::set<M> tunnisteet;
    std::set<std::string_view> paatteet;
    for (const auto& tiedot : sointumallit()) {
        tarkista(tunnisteet.insert(tiedot.malli).second,"mallitunniste yksilöllinen");
        tarkista(paatteet.insert(tiedot.paate).second,"pääte yksilöllinen");
        tarkista(sointumallin_tiedot(tiedot.malli)==&tiedot,"mallin haku");
    }
    for (const auto& x : esimerkit) {
        const auto s=Sointu::luo(c,x.malli);
        tarkista(s.has_value(),x.merkki);
        if (!s) continue;
        tarkista(s->merkki()==x.merkki,x.merkki);
        std::string nimet;
        for (auto savel : s->savelluokat()) {
            if (!nimet.empty()) nimet+=' ';
            nimet+=savel.nimi();
        }
        tarkista(nimet==x.savelet,x.savelet);
        tarkista(s->kaannos()==0 && !s->basso(),"perusmuoto");
    }
    const auto am7=Sointu::luo(a,M::m7,g);
    tarkista(am7 && am7->merkki()=="Am7/G" && am7->kaannos()==3,"Am7/G");
    tarkista(Sointu::luo(c,M::duuri,e)->kaannos()==1,"ensimmäinen käännös");
    tarkista(Sointu::luo(c,M::duuri,g)->kaannos()==2,"toinen käännös");
    tarkista(Sointu::luo(c,M::duuri,f)->merkki()=="C/F","sointuun kuulumaton basso");
    tarkista(!Sointu::luo(c,M::duuri,f)->kaannos(),"ei käännöstä");
    tarkista(Sointu::luo(c,M::duuri69,g)->merkki()=="C6/9/G","merkki ei ole jäsennysmuoto");
    tarkista(Sointu::luo(c,M::dom13,a)->kaannos()==6,"laajan soinnun käännös");
    const auto cs=*Savelluokka::luo('C',1);
    const auto db=*Savelluokka::luo('D',-1);
    const auto csduuri=Sointu::luo(cs,M::duuri,db);
    tarkista(csduuri && csduuri->kaannos()==0 && csduuri->merkki()=="C#/Db","enharmoninen basso");
    tarkista(!Sointu::luo(*Savelluokka::luo('G',2),M::aug),"kolminkertainen etumerkki");
    tarkista(!Sointu::luo(c,static_cast<M>(999)) && !sointumallin_tiedot(static_cast<M>(999)),"tuntematon malli");
    const auto maj9=Sointu::luo(c,M::maj9);
    tarkista(maj9->laatu()==L::duuri && maj9->lisat().size()==2 &&
             maj9->lisat()[0]=="maj7" && maj9->lisat()[1]=="9","johdetut lisät");
    tarkista(Sointu::luo(c,M::m7b5)->laatu()==L::vahennetty,"puolivähennetyn laatu");
    tarkista(Sointu::luo(c,M::dom13)->lisat().size()==4,"täysi 13-rakenne");

    // Riippumaton kirjoitusasujen tarkistus kaikilla 35 perussävelellä.
    constexpr std::string_view kirjaimet="CDEFGAB";
    constexpr int luonnolliset[]={0,2,4,5,7,9,11};
    int kelvollisia=0;
    for (std::size_t p=0;p<kirjaimet.size();++p) {
        for (int muunnos=-2;muunnos<=2;++muunnos) {
            const auto pohja=*Savelluokka::luo(kirjaimet[p],muunnos);
            for (const auto& tiedot : sointumallit()) {
                std::vector<Savelluokka> odotetut;
                bool kelpaa=true;
                std::set<int> soivat;
                for (auto vali : tiedot.savelet()) {
                    const auto indeksi=p+static_cast<std::size_t>(vali.aste-1);
                    const int luontainen=luonnolliset[indeksi%7]+12*static_cast<int>(indeksi/7);
                    const int korjaus=luonnolliset[p]+muunnos+vali.puolisavelet-luontainen;
                    const auto n=Savelluokka::luo(kirjaimet[indeksi%7],korjaus);
                    if (!n) { kelpaa=false; break; }
                    odotetut.push_back(*n);
                    tarkista(soivat.insert(n->numero()).second,"uniikki soiva sävelluokka");
                    if (vali.poisjatettavissa)
                        tarkista((vali.aste==5 && vali.puolisavelet==7) ||
                            (vali.aste==9 && vali.puolisavelet==14 &&
                             (tiedot.malli==M::dom11 || tiedot.malli==M::dom13)) ||
                            (vali.aste==11 && vali.puolisavelet==17 && tiedot.malli==M::dom13),
                            "vain erikseen hyväksytyt poisjätettävät sävelet");
                }
                const auto s=Sointu::luo(pohja,tiedot.malli);
                tarkista(s.has_value()==kelpaa,"kirjoitusasun rajat");
                if (!s) continue;
                ++kelvollisia;
                tarkista(s->savelluokat()==odotetut,"kirjoitettu transponointi");
                tarkista(s->laatu()==tiedot.laatu,"johdettu laatu");
                for (std::size_t i=0;i<odotetut.size();++i) {
                    const auto kaannos=Sointu::luo(pohja,tiedot.malli,odotetut[i]);
                    tarkista(kaannos && kaannos->kaannos()==static_cast<int>(i),"kaikki käännökset");
                }
            }
        }
    }
    if (virheita) std::cerr << virheita << " virhettä\n";
    else std::cout << kelvollisia << " kelvollista sointumallin kirjoitusasua\n";
    return virheita ? 1 : 0;
}
