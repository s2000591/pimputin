#include "harmonia/savel.h"

#include <array>
#include <charconv>
#include <system_error>

namespace harmonia {
namespace {
constexpr std::string_view kirjaimet = "CDEFGAB";
constexpr std::array<int, 7> luonnolliset = {0, 2, 4, 5, 7, 9, 11};

// Kutsutaan vasta, kun kirjain on validoitu.
int indeksi(char kirjain) noexcept {
    return static_cast<int>(kirjaimet.find(kirjain));
}
}

std::optional<Savelluokka> Savelluokka::luo(char kirjain, int muunnos) noexcept {
    if (kirjaimet.find(kirjain) == std::string_view::npos || muunnos < -2 || muunnos > 2)
        return std::nullopt;
    return Savelluokka(kirjain, muunnos);
}

int Savelluokka::numero() const noexcept {
    return (luonnolliset[indeksi(kirjain_)] + muunnos_ + 12) % 12;
}

std::string Savelluokka::nimi() const {
    std::string tulos(1, kirjain_);
    if (muunnos_ > 0) tulos.append(static_cast<std::size_t>(muunnos_), '#');
    if (muunnos_ < 0) tulos.append(static_cast<std::size_t>(-muunnos_), 'b');
    return tulos;
}

std::optional<Savel> Savel::luo(char kirjain, int muunnos, int oktaavi) noexcept {
    const auto luokka = Savelluokka::luo(kirjain, muunnos);
    // Tarkista ennen kertolaskua. B#-2 voi viela olla MIDI 0.
    if (!luokka || oktaavi < -2 || oktaavi > 9) return std::nullopt;
    const Savel savel(*luokka, oktaavi);
    if (savel.midi() < 0 || savel.midi() > 127) return std::nullopt;
    return savel;
}

int Savel::midi() const noexcept {
    // Etumerkki voi siirtaa soivan korkeuden viereiseen oktaaviin.
    return 12 * (oktaavi_ + 1) + luonnolliset[indeksi(kirjain())] + muunnos();
}

int Savel::diatoninen() const noexcept {
    return 7 * oktaavi_ + indeksi(kirjain());
}

std::string Savel::nimi() const {
    return luokka_.nimi() + std::to_string(oktaavi_);
}

std::optional<Savel> savel_nimesta(std::string_view nimi) noexcept {
    if (nimi.empty() || kirjaimet.find(nimi.front()) == std::string_view::npos)
        return std::nullopt;
    const char kirjain = nimi.front();
    nimi.remove_prefix(1);
    int muunnos = 0;
    if (!nimi.empty() && (nimi.front() == '#' || nimi.front() == 'b')) {
        const char merkki = nimi.front();
        while (!nimi.empty() && nimi.front() == merkki) {
            muunnos += merkki == '#' ? 1 : -1;
            if (muunnos < -2 || muunnos > 2) return std::nullopt;
            nimi.remove_prefix(1);
        }
    }
    if (nimi.empty()) return std::nullopt;
    // Kanonisessa nimessa ei ole plusmerkkia, etunollia tai negatiivista nollaa.
    if ((nimi.front() == '0' && nimi.size() > 1) || nimi.starts_with("-0"))
        return std::nullopt;
    int oktaavi = 0;
    const auto loppu = nimi.data() + nimi.size();
    const auto tulos = std::from_chars(nimi.data(), loppu, oktaavi);
    if (tulos.ec != std::errc{} || tulos.ptr != loppu) return std::nullopt;
    return Savel::luo(kirjain, muunnos, oktaavi);
}

} // namespace harmonia
