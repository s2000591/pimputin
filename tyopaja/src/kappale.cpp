#include "kappale.h"

#include <QJsonArray>

#include <numeric>

namespace paja {

using harmonia::Asteikko;
using harmonia::Savel;
using harmonia::Savelluokka;

namespace {
const std::vector<std::pair<Asteikko, QString>> &asteikot()
{
    static const std::vector<std::pair<Asteikko, QString>> lista = {
        {Asteikko::duuri, QStringLiteral("duuri")},
        {Asteikko::luonnollinen_molli, QStringLiteral("luonnollinen molli")},
        {Asteikko::harmoninen_molli, QStringLiteral("harmoninen molli")},
        {Asteikko::melodinen_molli, QStringLiteral("melodinen molli")},
        {Asteikko::doorinen, QStringLiteral("doorinen")},
        {Asteikko::fryyginen, QStringLiteral("fryyginen")},
        {Asteikko::lyydinen, QStringLiteral("lyydinen")},
        {Asteikko::miksolyydinen, QStringLiteral("miksolyydinen")},
        {Asteikko::lokrinen, QStringLiteral("lokrinen")},
    };
    return lista;
}
}

QString asteikonNimi(Asteikko a)
{
    for (const auto &[asteikko, nimi] : asteikot())
        if (asteikko == a)
            return nimi;
    return QStringLiteral("duuri");
}

QString asteikonNayttonimi(Asteikko a)
{
    // Samassa järjestyksessä kuin asteikot(): tallennusnimet ovat suomea, käyttöliittymä englantia.
    static const char *nimet[] = {"major", "natural minor", "harmonic minor", "melodic minor", "dorian",
                                  "phrygian", "lydian", "mixolydian", "locrian"};
    const int i = asteikkojenNimet().indexOf(asteikonNimi(a));
    return QString::fromLatin1(nimet[i >= 0 && i < 9 ? i : 0]);
}

QStringList asteikkojenNimet()
{
    QStringList nimet;
    for (const auto &pari : asteikot())
        nimet << pari.second;
    return nimet;
}

std::optional<Asteikko> asteikkoNimesta(const QString &nimi)
{
    for (const auto &[asteikko, n] : asteikot())
        if (n == nimi)
            return asteikko;
    return std::nullopt;
}

std::optional<Savelluokka> luokkaNimesta(const QString &nimi)
{
    // Lainataan ytimen jäsennystä: lisätään oktaavi ja otetaan sävelluokka.
    const auto savel = harmonia::savel_nimesta((nimi + QLatin1Char('4')).toStdString());
    if (!savel)
        return std::nullopt;
    return savel->kirjoitettu_savelluokka();
}

QString murtona(int rivit)
{
    const int jakaja = std::gcd(rivit, RIVIA_ISKUSSA);
    const int osoittaja = rivit / jakaja, nimittaja = RIVIA_ISKUSSA / jakaja;
    return nimittaja == 1 ? QString::number(osoittaja)
                          : QStringLiteral("%1/%2").arg(osoittaja).arg(nimittaja);
}

int riveiksi(const QString &murto)
{
    const QStringList osat = murto.split(QLatin1Char('/'));
    bool ok1 = false, ok2 = true;
    const int osoittaja = osat.value(0).toInt(&ok1);
    const int nimittaja = osat.size() > 1 ? osat[1].toInt(&ok2) : 1;
    if (!ok1 || !ok2 || osat.size() > 2 || nimittaja <= 0 || osoittaja < 0)
        return -1;
    // Ruudukko on kuudestoistaosia: muut jaot (esim. triolit) eivät vielä mahdu siihen.
    if ((osoittaja * RIVIA_ISKUSSA) % nimittaja != 0)
        return -1;
    return osoittaja * RIVIA_ISKUSSA / nimittaja;
}

std::optional<Savel> kirjoita(int midi, const std::optional<harmonia::Savellaji> &laji)
{
    static const char kirjaimet[] = "CDEFGAB";
    static const int luonnolliset[] = {0, 2, 4, 5, 7, 9, 11};
    const int luokka = ((midi % 12) + 12) % 12;
    // Ehdokkaat: jokainen kirjain, jolla sävel syntyy enintään yhdellä etumerkillä.
    std::optional<Savel> paras;
    int parasPisteet = -1;
    for (int i = 0; i < 7; ++i) {
        for (int muunnos = -1; muunnos <= 1; ++muunnos) {
            if (((luonnolliset[i] + muunnos) % 12 + 12) % 12 != luokka)
                continue;
            // Oktaavi kirjaimen mukaan: B#3 soi kuten C4, Cb4 kuten B3.
            const int oktaavi = (midi - luonnolliset[i] - muunnos) / 12 - 1;
            const auto savel = Savel::luo(kirjaimet[i], muunnos, oktaavi);
            if (!savel || savel->midi() != midi)
                continue;
            int pisteet = muunnos == 0 ? 2 : 1;                       // luonnollinen sävel ensin
            if (laji) {
                if (laji->sisaltaa(savel->kirjoitettu_savelluokka()))
                    pisteet = 10;                                     // asteikon oma kirjoitusasu
                else if (muunnos != 0 && (muunnos > 0) == (laji->etumerkit() >= 0))
                    pisteet = 3;                                      // etumerkinnän suuntaan
            } else if (muunnos > 0) {
                pisteet = 3;
            }
            if (pisteet > parasPisteet) {
                parasPisteet = pisteet;
                paras = savel;
            }
        }
    }
    return paras;
}

Kappale::Kappale()
{
    melodia.resize(rivit());
    versiot.push_back(Versio{QStringLiteral("A"), std::vector<QString>(rivit()), QString()});
}

void Kappale::asetaTahteja(int uusi)
{
    tahteja = std::clamp(uusi, 1, 64);
    melodia.resize(rivit());
    for (Versio &v : versiot)
        v.soinnut.resize(rivit());
}

std::optional<harmonia::Savellaji> Kappale::savellaji() const
{
    const auto luokka = luokkaNimesta(perus);
    if (!luokka)
        return std::nullopt;
    return harmonia::Savellaji::luo(*luokka, asteikko);
}

void Kappale::asetaNuotti(int rivi, const Savel &savel)
{
    if (rivi >= 0 && rivi < rivit())
        melodia[rivi] = Solu{Solu::Tyyppi::Nuotti, savel};
}

void Kappale::asetaKatko(int rivi)
{
    if (rivi >= 0 && rivi < rivit())
        melodia[rivi] = Solu{Solu::Tyyppi::Katko, std::nullopt};
}

void Kappale::tyhjenna(int rivi)
{
    if (rivi >= 0 && rivi < rivit())
        melodia[rivi] = Solu{};
}

void Kappale::asetaSointu(int versio, int rivi, const QString &merkki)
{
    if (versio >= 0 && versio < int(versiot.size()) && rivi >= 0 && rivi < rivit())
        versiot[versio].soinnut[rivi] = merkki.trimmed();
}

int Kappale::lisaaVersio(const QString &nimi_, int kopioitava)
{
    Versio v{nimi_, std::vector<QString>(rivit()), QString()};
    if (kopioitava >= 0 && kopioitava < int(versiot.size()))
        v.soinnut = versiot[kopioitava].soinnut;
    versiot.push_back(v);
    return int(versiot.size()) - 1;
}

std::vector<MelodiaNuotti> Kappale::nuotit() const
{
    std::vector<MelodiaNuotti> tulos;
    for (int r = 0; r < rivit(); ++r) {
        if (melodia[r].tyyppi != Solu::Tyyppi::Nuotti)
            continue;
        int loppu = r + 1;
        while (loppu < rivit() && melodia[loppu].tyyppi == Solu::Tyyppi::Tyhja)
            ++loppu;
        tulos.push_back(MelodiaNuotti{*melodia[r].savel, r, loppu - r});
    }
    return tulos;
}

std::vector<SointuJakso> Kappale::jaksot(int versio) const
{
    std::vector<SointuJakso> tulos;
    if (versio < 0 || versio >= int(versiot.size()))
        return tulos;
    const auto &sarake = versiot[versio].soinnut;
    for (int r = 0; r < rivit(); ++r) {
        if (sarake[r].isEmpty() || sarake[r] == SOINTUKATKO)
            continue;
        int loppu = r + 1;
        while (loppu < rivit() && sarake[loppu].isEmpty())
            ++loppu;
        tulos.push_back(SointuJakso{sarake[r], r, loppu - r});
    }
    return tulos;
}

QJsonObject Kappale::jsoniksi() const
{
    QJsonArray mel;
    for (const MelodiaNuotti &n : nuotit()) {
        mel.append(QJsonObject{{QStringLiteral("savel"), QString::fromStdString(n.savel.nimi())},
                               {QStringLiteral("alku"), murtona(n.alku)},
                               {QStringLiteral("kesto"), murtona(n.kesto)},
                               {QStringLiteral("aani"), QStringLiteral("mel")}});
    }
    QJsonArray ver;
    for (int i = 0; i < int(versiot.size()); ++i) {
        QJsonArray soinnut;
        for (const SointuJakso &j : jaksot(i)) {
            soinnut.append(QJsonObject{{QStringLiteral("alku"), murtona(j.alku)},
                                       {QStringLiteral("kesto"), murtona(j.kesto)},
                                       {QStringLiteral("merkki"), j.merkki}});
        }
        ver.append(QJsonObject{{QStringLiteral("nimi"), versiot[i].nimi},
                               {QStringLiteral("soinnut"), soinnut},
                               {QStringLiteral("muistiinpanot"), versiot[i].muistiinpanot}});
    }
    return QJsonObject{
        {QStringLiteral("muoto"), 1},
        {QStringLiteral("nimi"), nimi},
        {QStringLiteral("tempo"), tempo},
        {QStringLiteral("tahtilaji"), QStringLiteral("4/4")},
        {QStringLiteral("tahteja"), tahteja},
        {QStringLiteral("savellaji"), QJsonObject{{QStringLiteral("perus"), perus},
                                                  {QStringLiteral("asteikko"), asteikonNimi(asteikko)}}},
        {QStringLiteral("melodia"), mel},
        {QStringLiteral("versiot"), ver},
    };
}

std::optional<Kappale> Kappale::jsonista(const QJsonObject &json, QString *virhe)
{
    auto epaonnistui = [virhe](const QString &syy) -> std::optional<Kappale> {
        if (virhe)
            *virhe = syy;
        return std::nullopt;
    };
    if (json.value(QStringLiteral("muoto")).toInt() != 1)
        return epaonnistui(QStringLiteral("Unknown file format"));
    Kappale k;
    k.versiot.clear();
    k.nimi = json.value(QStringLiteral("nimi")).toString(k.nimi);
    k.tempo = std::clamp(json.value(QStringLiteral("tempo")).toInt(90), 30, 300);
    k.asetaTahteja(json.value(QStringLiteral("tahteja")).toInt(4));
    const QJsonObject laji = json.value(QStringLiteral("savellaji")).toObject();
    const QString perus_ = laji.value(QStringLiteral("perus")).toString(QStringLiteral("C"));
    if (!luokkaNimesta(perus_))
        return epaonnistui(QStringLiteral("Bad key: %1").arg(perus_));
    k.perus = perus_;
    k.asteikko = asteikkoNimesta(laji.value(QStringLiteral("asteikko")).toString()).value_or(Asteikko::duuri);

    const QJsonArray melodiaJson = json.value(QStringLiteral("melodia")).toArray();
    for (const QJsonValue &arvo : melodiaJson) {
        const QJsonObject o = arvo.toObject();
        const auto savel = harmonia::savel_nimesta(o.value(QStringLiteral("savel")).toString().toStdString());
        const int alku = riveiksi(o.value(QStringLiteral("alku")).toString());
        const int kesto = riveiksi(o.value(QStringLiteral("kesto")).toString());
        if (!savel || alku < 0 || kesto <= 0 || alku + kesto > k.rivit())
            return epaonnistui(QStringLiteral("Bad melody note: %1").arg(o.value(QStringLiteral("savel")).toString()));
        k.asetaNuotti(alku, *savel);
        // Jos nuotti loppuu ennen seuraavaa, loppuun tarvitaan katko. Seuraava nuotti korvaa sen.
        if (alku + kesto < k.rivit() && k.melodia[alku + kesto].tyyppi == Solu::Tyyppi::Tyhja)
            k.asetaKatko(alku + kesto);
    }
    const QJsonArray versiotJson = json.value(QStringLiteral("versiot")).toArray();
    for (const QJsonValue &arvo : versiotJson) {
        const QJsonObject o = arvo.toObject();
        const int i = k.lisaaVersio(o.value(QStringLiteral("nimi")).toString(QStringLiteral("?")));
        k.versiot[i].muistiinpanot = o.value(QStringLiteral("muistiinpanot")).toString();
        const QJsonArray soinnut = o.value(QStringLiteral("soinnut")).toArray();
        for (const QJsonValue &s : soinnut) {
            const QJsonObject so = s.toObject();
            const int alku = riveiksi(so.value(QStringLiteral("alku")).toString());
            const int kesto = riveiksi(so.value(QStringLiteral("kesto")).toString());
            if (alku < 0 || kesto <= 0 || alku + kesto > k.rivit())
                return epaonnistui(QStringLiteral("Bad chord position"));
            k.asetaSointu(i, alku, so.value(QStringLiteral("merkki")).toString());
            if (alku + kesto < k.rivit() && k.versiot[i].soinnut[alku + kesto].isEmpty())
                k.asetaSointu(i, alku + kesto, SOINTUKATKO);
        }
    }
    if (k.versiot.empty())
        k.lisaaVersio(QStringLiteral("A"));
    return k;
}

Kappale esimerkki()
{
    Kappale k;
    k.nimi = QStringLiteral("Example");
    k.tempo = 84;
    const auto laji = k.savellaji();
    // Pieni C-duurimelodia: kaksi tahtia kysymystä, kaksi vastausta.
    const int savelet[] = {76, 74, 72, 74, 76, 76, 76, -1, 74, 74, 74, -1, 76, 79, 79, -1,
                           76, 74, 72, 74, 76, 76, 76, 76, 74, 74, 76, 74, 72, -1, -1, -1};
    for (int i = 0; i < 32; ++i) {
        if (savelet[i] < 0)
            continue;
        if (const auto s = kirjoita(savelet[i], laji))
            k.asetaNuotti(i * 2, *s);
    }
    k.versiot[0].nimi = QStringLiteral("Plain");
    const char *perus[] = {"C", "G", "C", "G", "C", "F", "G", "C"};
    for (int i = 0; i < 8; ++i)
        k.asetaSointu(0, i * 8, QString::fromLatin1(perus[i]));
    k.versiot[0].muistiinpanot = QStringLiteral("Bright and settled. Nothing surprising.");
    const int b = k.lisaaVersio(QStringLiteral("Borrowed"));
    const char *lainattu[] = {"Am7", "Em7", "Fmaj7", "G7sus4", "Am7", "Fm6", "Abmaj7", "C"};
    for (int i = 0; i < 8; ++i)
        k.asetaSointu(b, i * 8, QString::fromLatin1(lainattu[i]));
    k.versiot[b].muistiinpanot = QStringLiteral("Softer, wistful. The Fm6 and Abmaj7 pull it somewhere darker before home.");
    return k;
}

} // namespace paja
