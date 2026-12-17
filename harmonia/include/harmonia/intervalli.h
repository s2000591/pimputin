#pragma once

#include "harmonia/savel.h"

namespace harmonia {

enum class Intervallilaatu { puhdas, suuri, pieni, ylinouseva, vahennetty };
enum class Konsonanssi { taydellinen, epataydellinen, dissonanssi };

// Kaksi allekirjoitettua erotusta säilyttää sekä nuottikuvan että soivan liikkeen.
struct Intervalli {
    // Esim. luo(2,3) on pieni terssi. Hylkää erotukset, joita mikään
    // tuettu kirjoitettu MIDI-alueen sävelpari ei voi muodostaa.
    static std::optional<Intervalli> luo(int askelero, int puolisavelet) noexcept;
    // Esim. C4 -> Eb4: askelero 2, puolisävelet 3.
    static Intervalli valilla(const Savel& alku, const Savel& loppu) noexcept;
    // Diatoninen askelero: C4 -> G3 = -3.
    int askelero() const noexcept { return askelero_; }
    // Soiva erotus: B#3 -> Cb4 = -1, vaikka askelero on +1.
    int puolisavelet() const noexcept { return puolisavelet_; }
    // Intervallin numero: priimi 1, oktaavi 8, nooni 9.
    int asteet() const noexcept;
    // Poikkeama puhtaasta tai suuresta intervallista; pieni terssi = -1.
    // Suunta määräytyy kirjoitetusta askelerosta, priimissä käytetään itseisarvoa.
    int poikkeama() const noexcept;
    // Esim. C4 -> F#4 on ylinouseva, C4 -> Gb4 vähennetty.
    Intervallilaatu laatu() const noexcept;
    // Ylinousevan/vähennetyn lajin kertaluku (1 tavallinen, 2 kaksinkertainen);
    // muille laaduille 0. Ei rajata epätavallisia kirjoitusasuja pois.
    int kertaluku() const noexcept;
    // Suomenkielinen nimi ilman suuntaa, esim. "pieni terssi".
    std::string nimi() const;
    // Perinteinen abstrakti intervalliluokitus, ei tyylikohtainen sääntö.
    // Puhdas kvartti on tässä täydellinen; bassoa vasten se voi olla dissonanssi.
    Konsonanssi perinteinen_konsonanssi() const noexcept;
    // Kaksi intervallia on sama, kun molemmat allekirjoitetut erotukset täsmäävät.
    bool operator==(const Intervalli&) const noexcept = default;

private:
    Intervalli(int askelero, int puolisavelet) noexcept
        : askelero_(askelero), puolisavelet_(puolisavelet) {}
    int askelero_;
    int puolisavelet_;
};

// Siirrä kirjoitettu sävel täsmällisesti: C4 + (3,6) = F#4;
// C4 + (4,6) = Gb4. Palauttaa tyhjän, jos MIDI tai etumerkki ei mahdu.
std::optional<Savel> transponoi(const Savel& savel, int askelero, int puolisavelet) noexcept;
// Siirrä valmiin intervallin verran: pienen terssin ylöspäin C4 -> Eb4.
std::optional<Savel> transponoi(const Savel& savel, const Intervalli& intervalli) noexcept;

} // namespace harmonia
