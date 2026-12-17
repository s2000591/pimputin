#include "harmonia/json.h"

#include <iostream>

namespace {
int virheita=0;
void tarkista(bool ehto,std::string_view viesti) {
    if (!ehto) { ++virheita; std::cerr << viesti << '\n'; }
}
}
int main() {
    using namespace harmonia;
    const auto c=savel_nimesta("B#3");
    tarkista(c && savel_jsonista(jsoniksi(*c))==c,"sävelkierros");
    tarkista(!savel_jsonista(60) && !savel_jsonista("H4"),"ei MIDI-arvausta");
    const auto p=savelluokka_jsonista("Bbb");
    tarkista(p && savelluokka_jsonista(jsoniksi(*p))==p,"sävelluokka");
    tarkista(!savelluokka_jsonista("C4") && !savelluokka_jsonista("C#b"),"luokan virheet");
    const auto aika=Murtoluku::luo(1,3);
    tarkista(aika && murtoluku_jsonista(jsoniksi(*aika))==aika,"trioli");
    tarkista(!murtoluku_jsonista(0.5) && !murtoluku_jsonista("2/4"),"kanoninen aika");
    const auto nuotti=nuotti_jsonista(Json::parse(R"({"savel":"Eb5","alku":"1/3","kesto":"2/3","aani":"S"})"));
    tarkista(nuotti && nuotti_jsonista(jsoniksi(*nuotti))==nuotti,"nuottikierros");
    tarkista(!nuotti_jsonista(Json::parse(R"({"savel":"C4","alku":"0","kesto":"0","aani":"S"})")),"nollakesto");
    tarkista(!nuotti_jsonista(Json::parse(R"({"savel":"C4","alku":"0","kesto":"1","foo":"S"})")),"väärä kenttä");
    const auto sl=savellaji_jsonista(Json::parse(R"({"perus":"B","asteikko":"lokrinen"})"));
    tarkista(sl && savellaji_jsonista(jsoniksi(*sl))==sl,"moodikierros");
    for (const auto& m:sointumallit()) {
        const auto s=Sointu::luo(*Savelluokka::luo('C',0),m.malli,*Savelluokka::luo('G',0));
        tarkista(s && sointu_jsonista(jsoniksi(*s))==s,"kaikki 30 sointumallia");
        if (s) {
            auto j=jsoniksi(*s);
            j["merkki"]="väärä";
            tarkista(!sointu_jsonista(j),"ristiriitainen johdettu kenttä");
        }
    }
    const auto tyyli=tyyli_jsonista(Json::parse(R"({"sallitut_mallit":["m","maj7#11"],"sointusavel":2})"));
    tarkista(tyyli && tyyli->sointusavel==2 && tyyli->sallitut_mallit &&
        tyyli->sallitut_mallit->size()==2,"tyyli");
    if (tyyli) {
        const auto t=tyyli_jsonista(jsoniksi(*tyyli));
        tarkista(t && jsoniksi(*t)==jsoniksi(*tyyli),"tyylikierros");
    }
    const auto raj=rajoitteet_jsonista(Json::parse(R"({"perus":"Db","vain_diatoniset":true})"));
    tarkista(raj && rajoitteet_jsonista(jsoniksi(*raj)).has_value(),"rajoitteet");
    tarkista(!rajoitteet_jsonista(Json::parse(R"({"basso":"laskeva"})")),"tuntematon rajoite");

    const auto duuri=aja_json("tunnista_sointu",R"({"schema":1,"savelet":["C4","E4","G4"]})");
    tarkista(duuri["ok"]==true && duuri["tulos"][0]["sointu"]["merkki"]=="C","tunnistus");
    tarkista(duuri["tulos"][0]["puuttuvat"].empty(),"täysi osuma");
    const auto klusteri=aja_json("analysoi_saveljoukko",R"({"schema":1,"savelet":["C4","Db4","D4"]})");
    tarkista(klusteri["ok"]==true && klusteri["tulos"]["intervalliluokat"]==Json::array({2,1,0,0,0,0}),"klusteri");
    const auto tyhja=aja_json("tunnista_sointu",R"({"schema":1,"savelet":[]})");
    tarkista(tyhja["ok"]==true && tyhja["tulos"].empty(),"tyhjä onnistunut");
    const auto intervalli=aja_json("intervalli",R"({"schema":1,"alku":"C4","loppu":"Gb4"})");
    tarkista(intervalli["ok"]==true && intervalli["tulos"]["asteet"]==5 &&
        intervalli["tulos"]["puolisavelet"]==6,"intervalli");
    tarkista(aja_json("transponoi",R"({"schema":1,"savel":"C4","askelero":3,"puolisavelet":6})")["tulos"]=="F#4","transponointi");
    tarkista(aja_json("sanasto",R"({"schema":1})")["tulos"].size()==30,"sanasto");
    const auto ehd=aja_json("sopivat_soinnut",R"({"schema":1,"melodia":[{"savel":"E4","alku":"0","kesto":"1","aani":"mel"}],"alku":"0","kesto":"1","tyyli":{"sallitut_mallit":["duuri"]},"rajoitteet":{"perus":"C"}})");
    tarkista(ehd["ok"]==true && ehd["tulos"].size()==1 &&
        ehd["tulos"][0]["roolit"][0]["rooli"]=="terssi","ehdotus");
    for (const auto* syote:{"{","[]","{}","{\"schema\":2,\"savelet\":[]}",
        "{\"schema\":1.0,\"savelet\":[]}","{\"schema\":1,\"savelet\":[60]}",
        "{\"schema\":1,\"savelet\":[],\"ylimaarainen\":true}",
        "{\"schema\":1,\"schema\":1,\"savelet\":[]}"}) {
        const auto v=aja_json("tunnista_sointu",syote);
        tarkista(v["ok"]==false && v.contains("virhe") && !v.contains("tulos"),"virhevastaus");
    }
    tarkista(aja_json("tuntematon",R"({"schema":1})")["ok"]==false,"tuntematon komento");
    tarkista(aja_json("transponoi",R"({"schema":1,"savel":"C4","askelero":18446744073709551615,"puolisavelet":6})")["ok"]==false,"kokonaislukuraja");
    tarkista(aja_json("sopivat_soinnut",R"({"schema":1,"melodia":[],"alku":"0","kesto":"1","rajoitteet":{"basso":"laskeva"}})")["ok"]==false,"ei ohiteta rajoitetta");
    tarkista(aja_json("sopivat_soinnut",R"({"schema":1,"melodia":[],"alku":"0","kesto":"1","rajoitteet":{"vain_diatoniset":true}})")["virhe"]["koodi"]=="savellaji_puuttuu","ytimen virhe");
    tarkista(aja_json("sanasto",std::string(1024u*1024u+1u,' '))["ok"]==false,"kokoraja");
    tarkista(aja_json("sanasto",std::string(70,'[')+std::string(70,']'))["ok"]==false,"syvyysraja");
    const auto uusi_tyyli=tyyli_jsonista(Json::parse(R"({"monimutkaisuus":0.2,"melodian_ulkopuolinen_sointusavel":0,"mallipainot":{"m":0.5}})"));
    tarkista(uusi_tyyli && uusi_tyyli->mallipainot.size()==1 &&
        uusi_tyyli->monimutkaisuus==0.2 && uusi_tyyli->mallipainot.at(Sointumalli::molli)==0.5,"uusi tyylidata");
    if (uusi_tyyli) {
        const auto t=tyyli_jsonista(jsoniksi(*uusi_tyyli));
        tarkista(t && jsoniksi(*t)==jsoniksi(*uusi_tyyli),"uuden tyylin kierros");
    }
    tarkista(!tyyli_jsonista(Json::parse(R"({"mallipainot":{"tuntematon":1}})")),"tuntematon mallipaino");
    const auto uusi_raja=rajoitteet_jsonista(Json::parse(R"({"vaadi_sointusavel":false,"vahimmaispisteet":-0.5,"enintaan":5})"));
    tarkista(uusi_raja && !uusi_raja->vaadi_sointusavel && uusi_raja->enintaan==5 &&
        uusi_raja->vahimmaispisteet==-0.5,"uudet rajoitteet");
    if (uusi_raja) {
        const auto t=rajoitteet_jsonista(jsoniksi(*uusi_raja));
        tarkista(t && jsoniksi(*t)==jsoniksi(*uusi_raja),"rajoitteiden kierros");
    }
    tarkista(!rajoitteet_jsonista(Json::parse(R"({"enintaan":-1})")) &&
        !rajoitteet_jsonista(Json::parse(R"({"enintaan":1.5})")),"virheelliset tulosrajat");
    const auto vajaa=aja_json("tunnista_sointu",R"({"schema":1,"savelet":["C3","E4","Bb4"],"asetukset":{"salli_vajaat":true,"ryhmittele_enharmoniset":true}})");
    bool c7_loytyi=false;
    if (vajaa["ok"]==true)
        for (const auto& ehdokas:vajaa["tulos"])
            if (ehdokas["sointu"]["merkki"]=="C7" && ehdokas["puuttuvat"].size()==1 &&
                ehdokas["puuttuvat"][0]["aste"]==5) c7_loytyi=true;
    tarkista(c7_loytyi,"vajaan soinnun JSON");
    tarkista(aja_json("tunnista_sointu",R"({"schema":1,"savelet":[],"asetukset":{"salli_vajaat":1}})")["ok"]==false,
        "asetuksen tyyppi");
    tarkista(aja_json("analysoi_saveljoukko",R"({"schema":1,"savelet":[],"asetukset":{"vieras":true}})")["ok"]==false,
        "tuntematon tunnistusrajoite");
    const auto palautettu=intervalli_jsonista(intervalli["tulos"]);
    tarkista(palautettu && jsoniksi(*palautettu)==intervalli["tulos"],"intervallin takaisinluku");
    tarkista(!intervalli_jsonista(Json::parse(R"({"askelero":0,"puolisavelet":5})")),"mahdoton intervalli");
    auto ristiriita=intervalli["tulos"];
    ristiriita["asteet"]=4;
    tarkista(!intervalli_jsonista(ristiriita),"ristiriitainen intervalli");
    const auto ryhma=aja_json("analysoi_saveljoukko",R"({"schema":1,"savelet":["C3","E4","Bb4"],"asetukset":{"salli_vajaat":true,"ryhmittele_enharmoniset":true}})");
    for (const auto* analyysi:{&klusteri,&ryhma}) {
        if ((*analyysi)["ok"]!=true) { tarkista(false,"analyysipyyntö"); continue; }
        const auto arvo=saveljoukko_jsonista((*analyysi)["tulos"]);
        tarkista(arvo && jsoniksi(*arvo)==(*analyysi)["tulos"],"säveljoukon takaisinluku");
        auto virheellinen=(*analyysi)["tulos"];
        virheellinen["intervalliluokat"][0]=99;
        tarkista(!saveljoukko_jsonista(virheellinen),"virheellinen intervallivektori");
    }
    if (vajaa["ok"]==true)
        for (const auto& ehdokas:vajaa["tulos"]) {
            const auto arvo=sointuehdokas_jsonista(ehdokas);
            tarkista(arvo && jsoniksi(*arvo)==ehdokas,"sointuehdokkaan takaisinluku");
            auto virheellinen=ehdokas;
            virheellinen["pisteet"]=9999;
            tarkista(!sointuehdokas_jsonista(virheellinen),"ristiriitainen pistesumma");
            virheellinen=ehdokas;
            virheellinen["puuttuvat"].push_back({{"aste",1},{"puolisavelet",0},{"poisjatettavissa",true}});
            tarkista(!sointuehdokas_jsonista(virheellinen),"pohja ei voi puuttua");
        }
    if (ehd["ok"]==true && ehd["tulos"].size()==1) {
        const auto& ehdotus=ehd["tulos"][0];
        const auto arvo=sointuehdotus_jsonista(ehdotus);
        tarkista(arvo && jsoniksi(*arvo)==ehdotus,"sointuehdotuksen takaisinluku");
        auto virheellinen=ehdotus;
        virheellinen["roolit"][0]["aikapeitto"]="2";
        tarkista(!sointuehdotus_jsonista(virheellinen),"peitto ylittää nuotin keston");
        virheellinen=ehdotus;
        virheellinen["roolit"][0]["sointuaste"]=5;
        virheellinen["roolit"][0]["rooli"]="kvintti";
        tarkista(!sointuehdotus_jsonista(virheellinen),"väärä sointuaste");
    }
    const auto asetukset=tunnistusasetukset_jsonista(Json::parse(R"({"salli_vajaat":true})"));
    tarkista(asetukset && jsoniksi(*asetukset)==Json({{"salli_vajaat",true},{"ryhmittele_enharmoniset",false}}),
        "asetusten takaisinluku");
    tarkista(!perustelu_jsonista(Json({{"tekija","x"},{"paino","1"}})),"perustelun tyyppi");
    return virheita ? 1 : 0;
}
