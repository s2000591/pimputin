#pragma once

#include "harmonia/savel.h"
#include <array>

namespace harmonia {

// Seitsemän diatonista moodia ja kaksi mollin muunnelmaa.
enum class Asteikko {
    duuri, luonnollinen_molli, harmoninen_molli, melodinen_molli,
    doorinen, fryyginen, lyydinen, miksolyydinen, lokrinen
};

// Aste suhteessa valitun asteikon kirjoitettuun säveleen.
struct Aste {
    int numero;    // 1–7
    int muunnos;   // Puolisävelero asteikon vastaavaan kirjaimeen.
    bool operator==(const Aste&) const noexcept = default;
};

struct Savellaji {
    // Esim. A + harmoninen_molli. Tyhjä, jos etumerkintä vaatii yli 7 merkkiä
    // tai asteikon kirjoitusasu ylittää tuetun kaksinkertaisen etumerkin.
    static std::optional<Savellaji> luo(Savelluokka perus, Asteikko asteikko) noexcept;
    // Kirjoitettu perussävel, esim. F#.
    Savelluokka perus() const noexcept { return perus_; }
    // Asteikon tyyppi, esim. doorinen.
    Asteikko asteikko() const noexcept { return asteikko_; }
    // Etumerkinnän määrä: F-duuri = -1, D-duuri = +2.
    // Mollin korotetut asteet eivät muuta etumerkintää.
    int etumerkit() const noexcept { return etumerkit_; }
    // Seitsemän kirjoitettua sävelluokkaa perussävelestä alkaen.
    // A-harmoninen molli: A B C D E F G#.
    std::array<Savelluokka, 7> savelluokat() const noexcept { return savelet_; }
    // Esim. C-duurissa Eb -> {3,-1}, D# -> {2,+1}.
    Aste aste(Savelluokka savel) const noexcept;
    // Sama analyysi oktaavilliselle sävelelle, esim. Eb4 -> {3,-1}.
    Aste aste(const Savel& savel) const noexcept { return aste(savel.kirjoitettu_savelluokka()); }
    // Kirjoitusasun mukainen jäsenyys: C-duurissa C on jäsen, B# ei.
    bool sisaltaa(Savelluokka savel) const noexcept { return aste(savel).muunnos == 0; }
    // Sama perus ja asteikkotyyppi tuottavat saman sävellajin.
    bool operator==(const Savellaji&) const noexcept = default;

private:
    Savellaji(Savelluokka perus, Asteikko asteikko, int etumerkit,
              std::array<Savelluokka, 7> savelet) noexcept
        : perus_(perus), asteikko_(asteikko), etumerkit_(etumerkit), savelet_(savelet) {}
    Savelluokka perus_;
    Asteikko asteikko_;
    int etumerkit_;
    std::array<Savelluokka, 7> savelet_;
};

} // namespace harmonia
