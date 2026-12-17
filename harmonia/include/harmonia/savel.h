#pragma once

#include <optional>
#include <string>
#include <string_view>

namespace harmonia {

// Kirjoitettu savelluokka ilman oktaavia. Esim. G# ja Ab ovat eri arvoja.
struct Savelluokka {
    // Luo kelvollinen savelluokka: esim. luo('F', 1) = F#.
    static std::optional<Savelluokka> luo(char kirjain, int muunnos) noexcept;
    // Esim. kirjain() == 'F'.
    char kirjain() const noexcept { return kirjain_; }
    // Esim. muunnos() == 1 ylennykselle.
    int muunnos() const noexcept { return muunnos_; }
    // Soiva savelluokka 0–11: F# = 6.
    int numero() const noexcept;
    // Kanoninen ASCII-nimi: F# tai Bbb.
    std::string nimi() const;
    // Vertaa kirjoitusasua: G# != Ab.
    bool operator==(const Savelluokka&) const noexcept = default;

private:
    Savelluokka(char kirjain, int muunnos) noexcept
        : kirjain_(kirjain), muunnos_(muunnos) {}
    char kirjain_;
    int muunnos_;
};

// Kirjoitettu savel. Vain kelvollisia arvoja voidaan rakentaa.
struct Savel {
    // Esim. luo('C', 0, 4) = keski-C; MIDI-alueen ulkopuolella tyhja.
    static std::optional<Savel> luo(char kirjain, int muunnos, int oktaavi) noexcept;
    // Esim. kirjain() == 'C'.
    char kirjain() const noexcept { return luokka_.kirjain(); }
    // Esim. muunnos() == -1 alennukselle.
    int muunnos() const noexcept { return luokka_.muunnos(); }
    // Esim. keski-C:n oktaavi() == 4.
    int oktaavi() const noexcept { return oktaavi_; }
    // Esim. B#3:n MIDI on 60, kuten C4:n.
    int midi() const noexcept;
    // Soiva savelluokka 0–11: C4 = 0.
    int savelluokka() const noexcept { return luokka_.numero(); }
    // Kirjoitettu savelluokka: B#3 -> B#.
    Savelluokka kirjoitettu_savelluokka() const noexcept { return luokka_; }
    // Viivastoindeksi: C4 = 28, B#3 = 27.
    int diatoninen() const noexcept;
    // Kanoninen kirjoitusasu: esim. Bb3.
    std::string nimi() const;
    // Vertaa kirjoitusasua: B#3 != C4.
    bool operator==(const Savel&) const noexcept = default;
    // Vertaa soivaa korkeutta: B#3 ja C4 ovat samankorkuisia.
    bool sama_korkeus(const Savel& toinen) const noexcept { return midi() == toinen.midi(); }

private:
    Savel(Savelluokka luokka, int oktaavi) noexcept : luokka_(luokka), oktaavi_(oktaavi) {}
    Savelluokka luokka_;
    int oktaavi_;
};

// Jasentaa kanonisen ASCII-nimen, esim. F##4 tai C-1. Virheesta tyhja.
std::optional<Savel> savel_nimesta(std::string_view nimi) noexcept;

} // namespace harmonia
