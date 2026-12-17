#include "harmonia/intervalli.h"

#include <array>
#include <cstdint>
#include <cstdlib>

namespace harmonia {
namespace {
constexpr std::array<int, 7> luonnolliset{0, 2, 4, 5, 7, 9, 11};
constexpr std::string_view kirjaimet = "CDEFGAB";

bool puhdasryhma(int asteet) noexcept {
    const int askel = (asteet - 1) % 7;
    return askel == 0 || askel == 3 || askel == 4;
}
}

std::optional<Intervalli> Intervalli::luo(int askelero,int puolisavelet) noexcept {
    // Sama kelvollisuus kuin valilla(): rajattu haku löytää todistajan.
    // Tarkistus käyttää transponointia, joten äärirajat ja kirjoitusasut
    // eivät tarvitse toista erillistä sääntöjärjestelmää.
    if (askelero < -83 || askelero > 83 || puolisavelet < -127 || puolisavelet > 127)
        return std::nullopt;
    for (char kirjain:kirjaimet)
        for (int muunnos=-2;muunnos<=2;++muunnos)
            for (int oktaavi=-2;oktaavi<=9;++oktaavi) {
                const auto alku=Savel::luo(kirjain,muunnos,oktaavi);
                if (alku && transponoi(*alku,askelero,puolisavelet))
                    return Intervalli(askelero,puolisavelet);
            }
    return std::nullopt;
}

Intervalli Intervalli::valilla(const Savel& alku, const Savel& loppu) noexcept {
    return Intervalli(loppu.diatoninen() - alku.diatoninen(), loppu.midi() - alku.midi());
}

int Intervalli::asteet() const noexcept {
    return std::abs(askelero_) + 1;
}

int Intervalli::poikkeama() const noexcept {
    const int askel = asteet() - 1;
    const int vertailu = 12 * (askel / 7) + luonnolliset[askel % 7];
    // Jos nuottikuva nousee mutta soiva korkeus laskee, erotus on negatiivinen.
    const int suunnattu = askelero_ == 0 ? std::abs(puolisavelet_)
                         : askelero_ < 0 ? -puolisavelet_ : puolisavelet_;
    return suunnattu - vertailu;
}

Intervallilaatu Intervalli::laatu() const noexcept {
    const int p = poikkeama();
    if (p > 0) return Intervallilaatu::ylinouseva;
    if (puhdasryhma(asteet()))
        return p == 0 ? Intervallilaatu::puhdas : Intervallilaatu::vahennetty;
    if (p == 0) return Intervallilaatu::suuri;
    if (p == -1) return Intervallilaatu::pieni;
    return Intervallilaatu::vahennetty;
}

int Intervalli::kertaluku() const noexcept {
    if (laatu() == Intervallilaatu::ylinouseva) return poikkeama();
    if (laatu() == Intervallilaatu::vahennetty)
        return -poikkeama() - (puhdasryhma(asteet()) ? 0 : 1);
    return 0;
}

std::string Intervalli::nimi() const {
    std::string etu;
    switch (laatu()) {
        case Intervallilaatu::puhdas: etu = "puhdas"; break;
        case Intervallilaatu::suuri: etu = "suuri"; break;
        case Intervallilaatu::pieni: etu = "pieni"; break;
        case Intervallilaatu::ylinouseva: etu = "ylinouseva"; break;
        case Intervallilaatu::vahennetty: etu = "vähennetty"; break;
    }
    if (kertaluku() > 1)
        etu = std::to_string(kertaluku()) + "-kertaisesti " + etu;
    constexpr std::array<std::string_view, 15> nimet{
        "priimi", "sekunti", "terssi", "kvartti", "kvintti", "seksti", "septimi",
        "oktaavi", "nooni", "desimi", "undesimi", "duodesimi", "tersdesimi",
        "kvartdesimi", "kaksoisoktaavi"
    };
    if (asteet() <= static_cast<int>(nimet.size()))
        return etu + " " + std::string(nimet[asteet() - 1]);
    return etu + " " + std::to_string(asteet()) + ". intervalli";
}

Konsonanssi Intervalli::perinteinen_konsonanssi() const noexcept {
    if (laatu() == Intervallilaatu::puhdas) return Konsonanssi::taydellinen;
    const int askel = (asteet() - 1) % 7;
    if ((askel == 2 || askel == 5) &&
        (laatu() == Intervallilaatu::suuri || laatu() == Intervallilaatu::pieni))
        return Konsonanssi::epataydellinen;
    return Konsonanssi::dissonanssi;
}

std::optional<Savel> transponoi(const Savel& savel, int askelero, int puolisavelet) noexcept {
    // Levennä ennen yhteenlaskua, myös INT_MIN/INT_MAX ovat turvallisia syötteitä.
    const auto diatoninen = static_cast<std::int64_t>(savel.diatoninen()) + askelero;
    const auto midi = static_cast<std::int64_t>(savel.midi()) + puolisavelet;
    if (midi < 0 || midi > 127 || diatoninen < -14 || diatoninen > 69)
        return std::nullopt;
    // C++:n negatiivinen jako pyöristää nollaan; nuottien oktaavit alaspäin.
    const int d = static_cast<int>(diatoninen);
    const int indeksi = (d % 7 + 7) % 7;
    const int oktaavi = (d - indeksi) / 7;
    const int luontainen = 12 * (oktaavi + 1) + luonnolliset[indeksi];
    const int muunnos = static_cast<int>(midi) - luontainen;
    return Savel::luo(kirjaimet[indeksi], muunnos, oktaavi);
}

std::optional<Savel> transponoi(const Savel& savel, const Intervalli& intervalli) noexcept {
    return transponoi(savel, intervalli.askelero(), intervalli.puolisavelet());
}
} // namespace harmonia
