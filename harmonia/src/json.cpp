#include "harmonia/json.h"

#include <algorithm>
#include <cmath>
#include <initializer_list>
#include <limits>
#include <set>
#include <stdexcept>
#include <utility>

namespace harmonia {
namespace {
using J=Json;
using M=Sointumalli;
using A=Asteikko;
using R=MelodianRooli;

// Tuntemattomia kenttiä ei ohiteta.
bool kentat(const J& j,std::initializer_list<std::string_view> sallitut) {
    if (!j.is_object()) return false;
    for (auto i=j.begin();i!=j.end();++i)
        if (std::find(sallitut.begin(),sallitut.end(),std::string_view(i.key()))==sallitut.end())
            return false;
    return true;
}

std::optional<std::string> teksti(const J& j) {
    if (!j.is_string()) return std::nullopt;
    return j.get<std::string>();
}

std::optional<int> kokonaisluku(const J& j) {
    if (j.is_number_unsigned()) {
        const auto n=j.get<std::uint64_t>();
        if (n>static_cast<std::uint64_t>(std::numeric_limits<int>::max())) return std::nullopt;
        return static_cast<int>(n);
    }
    if (!j.is_number_integer()) return std::nullopt;
    const auto n=j.get<std::int64_t>();
    if (n<std::numeric_limits<int>::min() || n>std::numeric_limits<int>::max()) return std::nullopt;
    return static_cast<int>(n);
}

constexpr std::pair<A,std::string_view> asteikot[]={
    {A::duuri,"duuri"},{A::luonnollinen_molli,"luonnollinen molli"},
    {A::harmoninen_molli,"harmoninen molli"},{A::melodinen_molli,"melodinen molli"},
    {A::doorinen,"doorinen"},{A::fryyginen,"fryyginen"},{A::lyydinen,"lyydinen"},
    {A::miksolyydinen,"miksolyydinen"},{A::lokrinen,"lokrinen"}
};
constexpr std::pair<Aani,std::string_view> aanet[]={
    {Aani::S,"S"},{Aani::A,"A"},{Aani::T,"T"},{Aani::B,"B"},{Aani::mel,"mel"}
};

template<class E,std::size_t N>
std::optional<E> tunniste(const J& j,const std::pair<E,std::string_view>(&taulu)[N]) {
    const auto nimi=teksti(j);
    if (!nimi) return std::nullopt;
    for (const auto& [arvo,t] : taulu) if (t==*nimi) return arvo;
    return std::nullopt;
}
template<class E,std::size_t N>
std::string_view nimi(E arvo,const std::pair<E,std::string_view>(&taulu)[N]) {
    for (const auto& [e,t] : taulu) if (arvo==e) return t;
    return {};
}

// Mallin pysyvä JSON-tunniste on pääte; tyhjän duuripäätteen sijasta "duuri".
std::string_view mallinimi(const SointumallinTiedot& malli) {
    return malli.malli==M::duuri ? "duuri" : malli.paate;
}
std::optional<M> malli_jsonista(const J& j) {
    const auto t=teksti(j);
    if (!t) return std::nullopt;
    for (const auto& m : sointumallit()) if (mallinimi(m)==*t) return m.malli;
    return std::nullopt;
}

std::string_view laatu(Sointulaatu l) {
    switch(l) {
        case Sointulaatu::kvintti:return "kvintti";
        case Sointulaatu::duuri:return "duuri";
        case Sointulaatu::molli:return "molli";
        case Sointulaatu::vahennetty:return "vähennetty";
        case Sointulaatu::ylinouseva:return "ylinouseva";
        case Sointulaatu::sus2:return "sus2";
        case Sointulaatu::sus4:return "sus4";
    }
    return {};
}

template<class T>
J valinnainen(const std::optional<T>& x) {
    return x ? jsoniksi(*x) : J(nullptr);
}

template<class T>
J lista(const std::vector<T>& x) {
    J tulos=J::array();
    for (const auto& a:x) tulos.push_back(jsoniksi(a));
    return tulos;
}

J virhe(std::string_view koodi,std::string_view viesti) {
    return {{"schema",1},{"ok",false},{"virhe",{{"koodi",koodi},{"viesti",viesti}}}};
}
J onnistui(J tulos) {
    return {{"schema",1},{"ok",true},{"tulos",std::move(tulos)}};
}
J syotevirhe() { return virhe("virheellinen_syote","Invalid or unsupported request fields."); }

template<class T,class F>
std::optional<std::vector<T>> lue_lista(const J& j,F lue) {
    // CLI on yhden työkalukutsun sovitin, ei suuren partituurin tuontityökalu.
    if (!j.is_array() || j.size()>256) return std::nullopt;
    std::vector<T> tulos;
    tulos.reserve(j.size());
    for (const auto& a:j) {
        auto x=lue(a);
        if (!x) return std::nullopt;
        tulos.push_back(std::move(*x));
    }
    return tulos;
}

std::string_view roolinimi(R r) {
    switch(r) {
        case R::pohja:return "pohja";
        case R::terssi:return "terssi";
        case R::kvintti:return "kvintti";
        case R::lisasavel:return "lisasavel";
        case R::mahdollinen_hajasavel:return "mahdollinen_hajasavel";
    }
    return {};
}

J kasittele(std::string_view toiminto,const J& j) {
    if (!j.is_object() || !j.contains("schema")) return syotevirhe();
    if (!j["schema"].is_number_integer() || j["schema"]!=1)
        return virhe("tuntematon_schema","Only schema 1 is supported.");

    if (toiminto=="tunnista_sointu" || toiminto=="analysoi_saveljoukko") {
        if (!kentat(j,{"schema","savelet","asetukset"}) || !j.contains("savelet")) return syotevirhe();
        const auto s=lue_lista<Savel>(j["savelet"],savel_jsonista);
        if (!s) return syotevirhe();
        Tunnistusasetukset asetukset;
        if (j.contains("asetukset")) {
            const auto& a=j["asetukset"];
            if (!kentat(a,{"salli_vajaat","ryhmittele_enharmoniset"})) return syotevirhe();
            for (const auto& [avain,kohde]:std::initializer_list<std::pair<const char*,bool*>>{
                    {"salli_vajaat",&asetukset.salli_vajaat},
                    {"ryhmittele_enharmoniset",&asetukset.ryhmittele_enharmoniset}}) {
                if (!a.contains(avain)) continue;
                if (!a[avain].is_boolean()) return syotevirhe();
                *kohde=a[avain].get<bool>();
            }
        }
        if (toiminto=="tunnista_sointu") return onnistui(lista(tunnista_sointu(*s,asetukset)));
        return onnistui(jsoniksi(analysoi_saveljoukko(*s,asetukset)));
    }
    if (toiminto=="sopivat_soinnut") {
        if (!kentat(j,{"schema","melodia","savellaji","alku","kesto","tyyli","rajoitteet"})
            || !j.contains("melodia") || !j.contains("alku") || !j.contains("kesto")) return syotevirhe();
        const auto melodia=lue_lista<Nuotti>(j["melodia"],nuotti_jsonista);
        const auto alku=murtoluku_jsonista(j["alku"]);
        const auto kesto=murtoluku_jsonista(j["kesto"]);
        std::optional<Savellaji> sl;
        if (j.contains("savellaji") && !j["savellaji"].is_null()) {
            sl=savellaji_jsonista(j["savellaji"]);
            if (!sl) return syotevirhe();
        }
        const auto tyyli=tyyli_jsonista(j.value("tyyli",J::object()));
        const auto rajoitteet=rajoitteet_jsonista(j.value("rajoitteet",J::object()));
        if (!melodia || !alku || !kesto || !tyyli || !rajoitteet) return syotevirhe();
        const auto t=sopivat_soinnut(*melodia,sl,*alku,*kesto,*tyyli,*rajoitteet);
        using V=Sointuehdotusvirhe;
        switch(t.virhe) {
            case V::ei_virhetta:return onnistui(lista(t.ehdotukset));
            case V::virheellinen_aika:return virhe("virheellinen_aika","Invalid time interval.");
            case V::aikapeitto_ei_mahdu:return virhe("aikapeitto_ei_mahdu","Overlap cannot be represented.");
            case V::virheellinen_tyyli:return virhe("virheellinen_tyyli","Invalid style.");
            case V::savellaji_puuttuu:return virhe("savellaji_puuttuu","A key is required for this constraint.");
            case V::virheelliset_rajoitteet:return virhe("virheelliset_rajoitteet","Invalid constraints.");
        }
    }
    if (toiminto=="intervalli") {
        if (!kentat(j,{"schema","alku","loppu"}) || !j.contains("alku") || !j.contains("loppu")) return syotevirhe();
        const auto a=savel_jsonista(j["alku"]), b=savel_jsonista(j["loppu"]);
        if (!a || !b) return syotevirhe();
        return onnistui(jsoniksi(Intervalli::valilla(*a,*b)));
    }
    if (toiminto=="transponoi") {
        if (!kentat(j,{"schema","savel","askelero","puolisavelet"}) || !j.contains("savel")
            || !j.contains("askelero") || !j.contains("puolisavelet")) return syotevirhe();
        const auto s=savel_jsonista(j["savel"]);
        const auto a=kokonaisluku(j["askelero"]), p=kokonaisluku(j["puolisavelet"]);
        if (!s || !a || !p) return syotevirhe();
        const auto t=transponoi(*s,*a,*p);
        if (!t) return virhe("transponointi_ei_mahdu","Transposition is outside supported pitch or spelling range.");
        return onnistui(jsoniksi(*t));
    }
    if (toiminto=="sointu") {
        if (!kentat(j,{"schema","sointu"}) || !j.contains("sointu")) return syotevirhe();
        const auto s=sointu_jsonista(j["sointu"]);
        if (!s) return syotevirhe();
        return onnistui(jsoniksi(*s));
    }
    if (toiminto=="sanasto") {
        if (!kentat(j,{"schema"})) return syotevirhe();
        J t=J::array();
        for (const auto& m:sointumallit()) {
            J rakenne=J::array();
            for (const auto& s:m.savelet())
                rakenne.push_back({{"aste",s.aste},{"puolisavelet",s.puolisavelet},{"poisjatettavissa",s.poisjatettavissa}});
            t.push_back({{"malli",mallinimi(m)},{"paate",m.paate},{"laatu",laatu(m.laatu)},{"rakenne",rakenne}});
        }
        return onnistui(t);
    }
    return virhe("tuntematon_toiminto","Unknown operation.");
}
} // namespace

std::optional<Savel> savel_jsonista(const Json& j) {
    const auto t=teksti(j);
    return t ? savel_nimesta(*t) : std::nullopt;
}
std::optional<Savelluokka> savelluokka_jsonista(const Json& j) {
    const auto t=teksti(j);
    if (!t || t->empty() || t->size()>3) return std::nullopt;
    const auto s=savel_nimesta(*t+"4");
    if (!s) return std::nullopt;
    return s->kirjoitettu_savelluokka();
}
std::optional<Murtoluku> murtoluku_jsonista(const Json& j) {
    const auto t=teksti(j);
    return t ? Murtoluku::tekstista(*t) : std::nullopt;
}
std::optional<Nuotti> nuotti_jsonista(const Json& j) {
    if (!kentat(j,{"savel","alku","kesto","aani"}) || j.size()!=4) return std::nullopt;
    const auto s=savel_jsonista(j["savel"]);
    const auto a=murtoluku_jsonista(j["alku"]), k=murtoluku_jsonista(j["kesto"]);
    const auto aan=tunniste(j["aani"],aanet);
    if (!s || !a || !k || !aan) return std::nullopt;
    return Nuotti::luo(*s,*a,*k,*aan);
}
std::optional<Savellaji> savellaji_jsonista(const Json& j) {
    if (!kentat(j,{"perus","asteikko"}) || j.size()!=2) return std::nullopt;
    const auto p=savelluokka_jsonista(j["perus"]);
    const auto a=tunniste(j["asteikko"],asteikot);
    if (!p || !a) return std::nullopt;
    return Savellaji::luo(*p,*a);
}
std::optional<Sointu> sointu_jsonista(const Json& j) {
    if (!kentat(j,{"perus","malli","basso","merkki","laatu","lisat","savelluokat","kaannos"})
        || !j.contains("perus") || !j.contains("malli")) return std::nullopt;
    const auto p=savelluokka_jsonista(j["perus"]);
    const auto m=malli_jsonista(j["malli"]);
    if (!p || !m) return std::nullopt;
    std::optional<Savelluokka> b;
    if (j.contains("basso") && !j["basso"].is_null()) {
        b=savelluokka_jsonista(j["basso"]);
        if (!b) return std::nullopt;
    }
    const auto s=Sointu::luo(*p,*m,b);
    if (!s) return std::nullopt;
    // Jos johdetut kentät annetaan, niiden pitää vastata kanonista mallia.
    const auto odotettu=jsoniksi(*s);
    for (const auto* k:{"merkki","laatu","lisat","savelluokat","kaannos"})
        if (j.contains(k) && j[k]!=odotettu[k]) return std::nullopt;
    return s;
}
std::optional<Tyyli> tyyli_jsonista(const Json& j) {
    if (!kentat(j,{"nimi","sallitut_mallit","sointusavel","enharmoninen_sointusavel",
                   "mahdollinen_hajasavel","savellajin_ulkopuolinen","monimutkaisuus",
                   "melodian_ulkopuolinen_sointusavel","mallipainot"})) return std::nullopt;
    Tyyli t;
    if (j.contains("nimi")) {
        const auto n=teksti(j["nimi"]);
        if (!n) return std::nullopt;
        t.nimi=*n;
    }
    if (j.contains("sallitut_mallit") && !j["sallitut_mallit"].is_null()) {
        const auto m=lue_lista<M>(j["sallitut_mallit"],malli_jsonista);
        if (!m) return std::nullopt;
        t.sallitut_mallit=*m;
    }
    for (const auto& [k,p]:std::initializer_list<std::pair<const char*,double*>>{
        {"sointusavel",&t.sointusavel},{"enharmoninen_sointusavel",&t.enharmoninen_sointusavel},
        {"mahdollinen_hajasavel",&t.mahdollinen_hajasavel},{"savellajin_ulkopuolinen",&t.savellajin_ulkopuolinen},
        {"monimutkaisuus",&t.monimutkaisuus},{"melodian_ulkopuolinen_sointusavel",&t.melodian_ulkopuolinen_sointusavel}}) {
        if (!j.contains(k)) continue;
        if (!j[k].is_number()) return std::nullopt;
        const double a=j[k].get<double>();
        if (!std::isfinite(a) || std::abs(a)>1000.0) return std::nullopt;
        *p=a;
    }
    if (j.contains("mallipainot")) {
        const auto& painot=j["mallipainot"];
        if (!painot.is_object() || painot.size()>30) return std::nullopt;
        t.mallipainot.clear();
        for (auto i=painot.begin();i!=painot.end();++i) {
            const auto m=malli_jsonista(J(i.key()));
            if (!m || !i.value().is_number()) return std::nullopt;
            const double p=i.value().get<double>();
            if (!std::isfinite(p) || std::abs(p)>1000.0) return std::nullopt;
            t.mallipainot.emplace(*m,p);
        }
    }
    return t;
}
std::optional<Sointurajoitteet> rajoitteet_jsonista(const Json& j) {
    if (!kentat(j,{"vain_diatoniset","perus","vaadi_sointusavel","vahimmaispisteet","enintaan"})) return std::nullopt;
    Sointurajoitteet t;
    if (j.contains("vain_diatoniset")) {
        if (!j["vain_diatoniset"].is_boolean()) return std::nullopt;
        t.vain_diatoniset=j["vain_diatoniset"].get<bool>();
    }
    if (j.contains("perus") && !j["perus"].is_null()) {
        t.perus=savelluokka_jsonista(j["perus"]);
        if (!t.perus) return std::nullopt;
    }
    if (j.contains("vaadi_sointusavel")) {
        if (!j["vaadi_sointusavel"].is_boolean()) return std::nullopt;
        t.vaadi_sointusavel=j["vaadi_sointusavel"].get<bool>();
    }
    if (j.contains("vahimmaispisteet") && !j["vahimmaispisteet"].is_null()) {
        if (!j["vahimmaispisteet"].is_number()) return std::nullopt;
        const double p=j["vahimmaispisteet"].get<double>();
        if (!std::isfinite(p)) return std::nullopt;
        t.vahimmaispisteet=p;
    }
    if (j.contains("enintaan") && !j["enintaan"].is_null()) {
        const auto n=kokonaisluku(j["enintaan"]);
        if (!n || *n<0) return std::nullopt;
        t.enintaan=static_cast<std::size_t>(*n);
    }
    return t;
}

Json jsoniksi(const Savel& a) { return a.nimi(); }
Json jsoniksi(const Savelluokka& a) { return a.nimi(); }
Json jsoniksi(const Murtoluku& a) { return a.teksti(); }
Json jsoniksi(const Nuotti& a) {
    return {{"savel",jsoniksi(a.savel())},{"alku",jsoniksi(a.alku())},
            {"kesto",jsoniksi(a.kesto())},{"aani",nimi(a.aani(),aanet)}};
}
Json jsoniksi(const Savellaji& a) {
    return {{"perus",jsoniksi(a.perus())},{"asteikko",nimi(a.asteikko(),asteikot)}};
}
Json jsoniksi(const Sointu& a) {
    J lisat=J::array();
    for (auto s:a.lisat()) lisat.push_back(s);
    const auto k=a.kaannos();
    return {{"perus",jsoniksi(a.perus())},{"malli",mallinimi(*sointumallin_tiedot(a.malli()))},
        {"basso",valinnainen(a.basso())},{"merkki",a.merkki()},{"laatu",laatu(a.laatu())},
        {"lisat",lisat},{"savelluokat",lista(a.savelluokat())},{"kaannos",k?J(*k):J(nullptr)}};
}
Json jsoniksi(const Tyyli& a) {
    J m=nullptr;
    if (a.sallitut_mallit) {
        m=J::array();
        for (auto id:*a.sallitut_mallit) {
            const auto* t=sointumallin_tiedot(id);
            if (!t) return nullptr;
            m.push_back(mallinimi(*t));
        }
    }
    for (double p:{a.sointusavel,a.enharmoninen_sointusavel,a.mahdollinen_hajasavel,a.savellajin_ulkopuolinen,
                   a.monimutkaisuus,a.melodian_ulkopuolinen_sointusavel})
        if (!std::isfinite(p) || std::abs(p)>1000.0) return nullptr;
    J painot=J::object();
    for (const auto& [id,p]:a.mallipainot) {
        const auto* tiedot=sointumallin_tiedot(id);
        if (!tiedot || !std::isfinite(p) || std::abs(p)>1000.0) return nullptr;
        painot[std::string(mallinimi(*tiedot))]=p;
    }
    return {{"nimi",a.nimi},{"sallitut_mallit",m},{"sointusavel",a.sointusavel},
        {"enharmoninen_sointusavel",a.enharmoninen_sointusavel},
        {"mahdollinen_hajasavel",a.mahdollinen_hajasavel},{"savellajin_ulkopuolinen",a.savellajin_ulkopuolinen},
        {"monimutkaisuus",a.monimutkaisuus},{"melodian_ulkopuolinen_sointusavel",a.melodian_ulkopuolinen_sointusavel},
        {"mallipainot",painot}};
}
Json jsoniksi(const Sointurajoitteet& a) {
    if ((a.vahimmaispisteet && !std::isfinite(*a.vahimmaispisteet)) ||
        (a.enintaan && *a.enintaan>static_cast<std::size_t>(std::numeric_limits<int>::max()))) return nullptr;
    return {{"vain_diatoniset",a.vain_diatoniset},{"perus",valinnainen(a.perus)},
        {"vaadi_sointusavel",a.vaadi_sointusavel},
        {"vahimmaispisteet",a.vahimmaispisteet?J(*a.vahimmaispisteet):J(nullptr)},
        {"enintaan",a.enintaan?J(*a.enintaan):J(nullptr)}};
}
Json jsoniksi(const Intervalli& a) {
    using L=Intervallilaatu;
    using K=Konsonanssi;
    constexpr std::pair<L,std::string_view> laadut[]={
        {L::puhdas,"puhdas"},{L::suuri,"suuri"},{L::pieni,"pieni"},
        {L::ylinouseva,"ylinouseva"},{L::vahennetty,"vähennetty"}};
    constexpr std::pair<K,std::string_view> konsonanssit[]={
        {K::taydellinen,"täydellinen"},{K::epataydellinen,"epätäydellinen"},{K::dissonanssi,"dissonanssi"}};
    return {{"askelero",a.askelero()},{"puolisavelet",a.puolisavelet()},{"asteet",a.asteet()},
        {"poikkeama",a.poikkeama()},{"kertaluku",a.kertaluku()},{"laatu",nimi(a.laatu(),laadut)},
        {"nimi",a.nimi()},{"konsonanssi",nimi(a.perinteinen_konsonanssi(),konsonanssit)}};
}
Json jsoniksi(const Perustelu& a) { return {{"tekija",a.tekija},{"paino",a.paino}}; }
Json jsoniksi(const Sointuehdokas& a) {
    J p=J::array();
    for (const auto& s:a.puuttuvat)
        p.push_back({{"aste",s.aste},{"puolisavelet",s.puolisavelet},{"poisjatettavissa",s.poisjatettavissa}});
    return {{"sointu",jsoniksi(a.sointu)},{"pisteet",a.pisteet},{"perustelut",lista(a.perustelut)},
            {"kirjoitusasu_tasmaa",a.kirjoitusasu_tasmaa},{"puuttuvat",p}};
}
Json jsoniksi(const Saveljoukko& a) {
    return {{"savelet",lista(a.savelet)},{"savelluokkajoukko",a.savelluokkajoukko},
            {"basso",valinnainen(a.basso)},{"intervalliluokat",a.intervalliluokat},{"vaihtoehdot",lista(a.vaihtoehdot)}};
}
Json jsoniksi(const NuotinRooli& a) {
    return {{"nuotti",jsoniksi(a.nuotti)},{"aikapeitto",jsoniksi(a.aikapeitto)},{"rooli",roolinimi(a.rooli)},
        {"sointuaste",a.sointuaste?J(*a.sointuaste):J(nullptr)},{"kirjoitusasu_tasmaa",a.kirjoitusasu_tasmaa}};
}
Json jsoniksi(const Sointuehdotus& a) {
    return {{"sointu",jsoniksi(a.sointu)},{"pisteet",a.pisteet},
        {"perustelut",lista(a.perustelut)},{"roolit",lista(a.roolit)}};
}

Json aja_json(std::string_view toiminto,std::string_view pyynto) {
    if (pyynto.size()>1024u*1024u) return virhe("liian_suuri_pyynto","Request exceeds 1 MiB.");
    try {
        // Hylkää liian syvä JSON ja toistuvat avaimet, ei viimeisen arvon hiljaista voittoa.
        std::vector<std::set<std::string>> avaimet;
        const auto tarkista=[&](int syvyys,J::parse_event_t tapahtuma,J& arvo) {
            if (syvyys>64) throw std::invalid_argument("depth");
            if (tapahtuma==J::parse_event_t::object_start) avaimet.emplace_back();
            if (tapahtuma==J::parse_event_t::key &&
                !avaimet.back().insert(arvo.get<std::string>()).second)
                throw std::invalid_argument("duplicate key");
            if (tapahtuma==J::parse_event_t::object_end) avaimet.pop_back();
            return true;
        };
        return kasittele(toiminto,J::parse(pyynto.begin(),pyynto.end(),tarkista));
    } catch (const J::exception&) {
        return virhe("virheellinen_json","Invalid JSON or field type.");
    } catch (const std::invalid_argument&) {
        return virhe("virheellinen_json","Excessive nesting or duplicate key.");
    }
}

} // namespace harmonia
