#include "harmonia/savel.h"

#include <array>
#include <iostream>
#include <limits>
#include <string>
#include <string_view>

namespace {
int virheita = 0;
// Ei assertia: tarkistus toimii myos Release-kaannoksessa.
void tarkista(bool ehto, std::string_view viesti) {
    if (!ehto) {
        ++virheita;
        std::cerr << viesti << '\n';
    }
}
}

int main() {
    using namespace harmonia;
    struct Esimerkki { const char* nimi; int midi; int diatoninen; };
    constexpr Esimerkki esimerkit[] = {
        {"C4", 60, 28}, {"F#4", 66, 31}, {"Bb3", 58, 27},
        {"B#3", 60, 27}, {"Cb4", 59, 28}, {"G#4", 68, 32}, {"Ab4", 68, 33},
        {"F##4", 67, 31}, {"Bbb4", 69, 34}, {"C-1", 0, -7},
        {"B#-2", 0, -8}, {"B##-2", 1, -8}, {"G9", 127, 67}, {"Abb9", 127, 68}
    };
    for (const auto& e : esimerkit) {
        const auto s = savel_nimesta(e.nimi);
        tarkista(s.has_value(), e.nimi);
        if (!s) continue;
        tarkista(s->midi() == e.midi, e.nimi);
        tarkista(s->diatoninen() == e.diatoninen, e.nimi);
        tarkista(s->nimi() == e.nimi, e.nimi);
        tarkista(s->savelluokka() == e.midi % 12, e.nimi);
    }
    const auto gis = savel_nimesta("G#4");
    const auto as = savel_nimesta("Ab4");
    if (gis && as) {
        tarkista(*gis != *as, "enharmonia: eri kirjoitusasu");
        tarkista(gis->sama_korkeus(*as), "enharmonia: sama korkeus");
        tarkista(gis->kirjoitettu_savelluokka() != as->kirjoitettu_savelluokka(), "eri luokat");
        tarkista(gis->savelluokka() == as->savelluokka(), "sama soiva luokka");
    }
    constexpr std::string_view virheelliset[] = {
        "", "H4", "c4", "C", "C#", "C###4", "Cbbb4", "C#b4", "Cb#4", "C4x", " C4", "C4 ",
        "C+4", "C04", "C-0", "C-01", "C--1", "C-", "C999999999999999999999", "C-99999999999999999",
        "Cb-1", "C-2", "A9", "C10", "C4.0", "C\t4"
    };
    for (auto teksti : virheelliset) tarkista(!savel_nimesta(teksti), teksti);
    tarkista(!Savel::luo('H', 0, 4), "virheellinen kirjain");
    tarkista(!Savel::luo('C', 3, 4), "virheellinen muunnos");
    tarkista(!Savel::luo('C', -3, 4), "virheellinen muunnos");
    tarkista(!Savel::luo('C', 0, std::numeric_limits<int>::max()), "oktaavin ylivuoto");
    tarkista(!Savel::luo('C', 0, std::numeric_limits<int>::min()), "oktaavin alivuoto");
    tarkista(!Savelluokka::luo('X', 0), "virheellinen savelluokka");
    tarkista(!Savelluokka::luo('C', 3), "virheellinen savelluokan muunnos");

    // Kaydaan kaikki kirjaimet, etumerkit ja mahdolliset MIDI-oktaavit lapi.
    constexpr std::string_view kirjaimet = "CDEFGAB";
    constexpr std::array<int, 7> luonnolliset = {0, 2, 4, 5, 7, 9, 11};
    std::array<bool, 128> katettu{};
    for (std::size_t i = 0; i < kirjaimet.size(); ++i) {
        for (int muunnos = -2; muunnos <= 2; ++muunnos) {
            for (int oktaavi = -3; oktaavi <= 10; ++oktaavi) {
                const int midi = 12 * (oktaavi + 1) + luonnolliset[i] + muunnos;
                const auto s = Savel::luo(kirjaimet[i], muunnos, oktaavi);
                tarkista(s.has_value() == (midi >= 0 && midi <= 127), "MIDI-raja");
                if (!s) continue;
                tarkista(s->midi() == midi, "MIDI-lasku");
                tarkista(s->diatoninen() == 7 * oktaavi + static_cast<int>(i), "diatoninen");
                tarkista(s->kirjain() == kirjaimet[i] && s->muunnos() == muunnos && s->oktaavi() == oktaavi, "kentat");
                tarkista(savel_nimesta(s->nimi()) == s, "edestakainen muunnos");
                if (midi >= 0 && midi <= 127) katettu[static_cast<std::size_t>(midi)] = true;
            }
        }
    }
    for (bool loytyi : katettu) tarkista(loytyi, "kaikki 128 MIDI-korkeutta");
    if (virheita) std::cerr << virheita << " virhetta\n";
    return virheita ? 1 : 0;
}
