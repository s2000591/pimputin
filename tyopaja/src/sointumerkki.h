#pragma once
// Sointumerkin jäsennys soittamista varten: "Am7/G" -> kirjoitetut sävelet ja basso.
//
// VÄLIAIKAINEN: sointujen varsinainen määrittely ja tunnistus kuuluvat harmoniaytimeen
// (GPT:n alue, harmonia 0.1). Kun ytimessä on Sointu, tämä tiedosto korvataan kutsulla sinne.
// Sanasto on sama 30 mallin lista, joka sovittiin docs/rajapinnat.md:ssä.

#include "harmonia/savel.h"

#include <QString>

#include <optional>
#include <vector>

namespace paja {

struct Sointu {
    QString malli;                                   // esim. "m7" (tyhjä = duurikolmisointu)
    std::vector<harmonia::Savelluokka> savelet;      // kirjoitettuina, perussävel ensin
    std::vector<int> asteet;                         // kunkin sävelen aste perussävelestä: 1, 3, 5, 7, 9 ...
    std::optional<harmonia::Savelluokka> basso;      // kauttaviivan jälkeinen basso, jos on
    harmonia::Savelluokka perus() const { return savelet.front(); }
};

// Jäsentää merkin. Tyhjä, jos perussävel tai malli ei ole tunnettu.
std::optional<Sointu> jasennaSointu(const QString &merkki);

// Soitettavat MIDI-sävelet: basso matalalla ja soinnun sävelet tiiviisti sen yläpuolella.
std::vector<int> asettele(const Sointu &sointu);

// Mikä melodian sävel on soinnussa: "root", "3rd", "5th", "7th", "9th" ... tai "non-chord tone".
// Vertailu tehdään soivan sävelluokan mukaan, jotta enharmoninen kirjoitusasu ei haittaa.
QString rooli(const Sointu &sointu, const harmonia::Savel &melodia);

} // namespace paja
