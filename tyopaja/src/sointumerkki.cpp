#include "sointumerkki.h"

#include "harmonia/intervalli.h"

#include <utility>

namespace paja {

using harmonia::Savel;
using harmonia::Savelluokka;

namespace {

// Intervalli perussävelestä: (diatoninen askelero, puolisävelet). Kaksi lukua säilyttävät
// kirjoitusasun: ylinouseva kvartti (3, 6) ja vähennetty kvintti (4, 6) ovat eri sävelet.
using Vali = std::pair<int, int>;
constexpr Vali S2{1, 2}, P3{2, 3}, S3{2, 4}, K4{3, 5}, YK4{10, 18}, V5{4, 6}, K5{4, 7}, Y5{4, 8},
    S6{5, 9}, V7{6, 9}, P7{6, 10}, S7{6, 11}, b9{8, 13}, N9{8, 14}, y9{8, 15}, U11{10, 17}, T13{12, 21};

struct Malli {
    const char *nimi;
    std::vector<Vali> valit;     // perussävelen lisäksi
};

// Sama 30 mallin sanasto kuin docs/rajapinnat.md:ssä. Pisimmät nimet ensin ei ole tarpeen,
// koska malli verrataan koko loppuosaan.
const std::vector<Malli> &mallit()
{
    static const std::vector<Malli> lista = {
        {"5", {K5}},
        {"", {S3, K5}},
        {"m", {P3, K5}},
        {"dim", {P3, V5}},
        {"aug", {S3, Y5}},
        {"sus2", {S2, K5}},
        {"sus4", {K4, K5}},
        {"6", {S3, K5, S6}},
        {"m6", {P3, K5, S6}},
        {"7", {S3, K5, P7}},
        {"maj7", {S3, K5, S7}},
        {"m7", {P3, K5, P7}},
        {"mMaj7", {P3, K5, S7}},
        {"m7b5", {P3, V5, P7}},
        {"dim7", {P3, V5, V7}},
        {"aug7", {S3, Y5, P7}},
        {"augMaj7", {S3, Y5, S7}},
        {"7sus4", {K4, K5, P7}},
        {"add9", {S3, K5, N9}},
        {"madd9", {P3, K5, N9}},
        {"6/9", {S3, K5, S6, N9}},
        {"9", {S3, K5, P7, N9}},
        {"maj9", {S3, K5, S7, N9}},
        {"m9", {P3, K5, P7, N9}},
        {"7b9", {S3, K5, P7, b9}},
        {"7#9", {S3, K5, P7, y9}},
        {"11", {S3, K5, P7, N9, U11}},
        {"13", {S3, K5, P7, N9, U11, T13}},
        {"maj7#11", {S3, K5, S7, YK4}},
        {"m11", {P3, K5, P7, N9, U11}},
    };
    return lista;
}

// Lukee alusta sävelluokan ("F#", "Bb") ja palauttaa sen sekä kuluneiden merkkien määrän.
std::optional<std::pair<Savelluokka, int>> lueLuokka(const QString &teksti)
{
    if (teksti.isEmpty())
        return std::nullopt;
    const char kirjain = teksti[0].toLatin1();
    int muunnos = 0, pituus = 1;
    while (pituus < teksti.size() && (teksti[pituus] == QLatin1Char('#') || teksti[pituus] == QLatin1Char('b'))) {
        // "Cb" on C-alennettu, mutta esim. "Cdim" alkaa d:llä: vain # ja b lasketaan etumerkeiksi.
        const int suunta = teksti[pituus] == QLatin1Char('#') ? 1 : -1;
        if (muunnos != 0 && (muunnos > 0) != (suunta > 0))
            break;
        muunnos += suunta;
        ++pituus;
    }
    const auto luokka = Savelluokka::luo(kirjain, muunnos);
    if (!luokka)
        return std::nullopt;
    return std::make_pair(*luokka, pituus);
}

std::optional<Savelluokka> siirra(Savelluokka perus, Vali vali)
{
    const auto pohja = Savel::luo(perus.kirjain(), perus.muunnos(), 3);
    if (!pohja)
        return std::nullopt;
    const auto tulos = harmonia::transponoi(*pohja, vali.first, vali.second);
    if (!tulos)
        return std::nullopt;       // vaatisi yli kaksinkertaisen etumerkin
    return tulos->kirjoitettu_savelluokka();
}

} // namespace

std::optional<Sointu> jasennaSointu(const QString &merkki)
{
    QString teksti = merkki.trimmed();
    const auto alku = lueLuokka(teksti);
    if (!alku)
        return std::nullopt;
    teksti = teksti.mid(alku->second);

    // Basso kauttaviivan jälkeen. "6/9" on malli, ei basso: basso alkaa aina kirjaimella A–G.
    std::optional<Savelluokka> basso;
    const int viiva = teksti.lastIndexOf(QLatin1Char('/'));
    if (viiva >= 0 && viiva + 1 < teksti.size() && teksti[viiva + 1].isLetter()) {
        const QString loppu = teksti.mid(viiva + 1);
        const auto b = lueLuokka(loppu);
        if (!b || b->second != loppu.size())
            return std::nullopt;
        basso = b->first;
        teksti = teksti.left(viiva);
    }
    // Yleiset rinnakkaiset kirjoitustavat samalle mallille.
    if (teksti == QLatin1String("M7") || teksti == QLatin1String("Maj7"))
        teksti = QStringLiteral("maj7");
    else if (teksti == QLatin1String("mM7"))
        teksti = QStringLiteral("mMaj7");
    else if (teksti == QLatin1String("69"))
        teksti = QStringLiteral("6/9");
    else if (teksti == QLatin1String("+"))
        teksti = QStringLiteral("aug");
    else if (teksti == QLatin1String("sus"))
        teksti = QStringLiteral("sus4");
    else if (teksti == QLatin1String("min") || teksti == QLatin1String("-"))
        teksti = QStringLiteral("m");

    for (const Malli &m : mallit()) {
        if (teksti != QLatin1String(m.nimi))
            continue;
        Sointu s;
        s.malli = teksti;
        s.savelet.push_back(alku->first);
        s.asteet.push_back(1);
        for (const Vali &v : m.valit) {
            const auto luokka = siirra(alku->first, v);
            if (!luokka)
                return std::nullopt;
            s.savelet.push_back(*luokka);
            // Aste intervallin numerosta: askelero 2 -> terssi (3), 8 -> nooni (9).
            // sus2 ja sus4 ovat asteet 2 ja 4, lisätty seksti 6.
            s.asteet.push_back(v.first + 1);
        }
        s.basso = basso;
        return s;
    }
    return std::nullopt;
}

std::vector<int> asettele(const Sointu &sointu)
{
    std::vector<int> tulos;
    // Basso oktaavissa 2 (C2 = 36), soinnun sävelet perussävelestä ylöspäin oktaavista 3 alkaen.
    const Savelluokka b = sointu.basso.value_or(sointu.perus());
    tulos.push_back(36 + b.numero());
    const int pohja = 48 + sointu.perus().numero();
    for (std::size_t i = 0; i < sointu.savelet.size(); ++i) {
        int vali = (sointu.savelet[i].numero() - sointu.perus().numero() + 12) % 12;
        if (sointu.asteet[i] > 8)
            vali += 12;                        // noonit ja sitä ylemmät oktaavia ylempänä
        tulos.push_back(pohja + vali);
    }
    return tulos;
}

QString rooli(const Sointu &sointu, const Savel &melodia)
{
    for (std::size_t i = 0; i < sointu.savelet.size(); ++i) {
        if (sointu.savelet[i].numero() != melodia.savelluokka())
            continue;
        const int aste = sointu.asteet[i];
        switch (aste) {
        case 1: return QStringLiteral("root");
        case 2: return QStringLiteral("2nd");
        case 3: return QStringLiteral("3rd");
        default: return QStringLiteral("%1th").arg(aste);
        }
    }
    return QStringLiteral("non-chord tone");
}

} // namespace paja
