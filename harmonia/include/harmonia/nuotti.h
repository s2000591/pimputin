#pragma once

#include "harmonia/murtoluku.h"
#include "harmonia/savel.h"

namespace harmonia {

// SATB tai yksittäinen melodia. Tekstimuodot sovitaan JSON-erässä.
enum class Aani { S, A, T, B, mel };

struct Nuotti {
    // Esim. C4, alku 0, kesto 1/2, mel. Hylkää negatiivisen alun,
    // nollakeston, negatiivisen keston ja esityskelvottoman loppuajan.
    static std::optional<Nuotti> luo(Savel savel, Murtoluku alku, Murtoluku kesto,
                                      Aani aani) noexcept;
    // Kirjoitettu sävel, esim. C4.
    Savel savel() const noexcept { return savel_; }
    // Alku neljäsosina, esim. 3/2.
    Murtoluku alku() const noexcept { return alku_; }
    // Positiivinen kesto, esim. trioli 1/3.
    Murtoluku kesto() const noexcept { return kesto_; }
    // Satsin ääni tai melodia, esim. Aani::mel.
    Aani aani() const noexcept { return aani_; }
    // Loppu = alku + kesto; luonti takaa tuloksen kelvollisuuden.
    Murtoluku loppu() const noexcept { return *alku_.lisaa(kesto_); }
    // Aikaväli [alku,loppu): loppurajalla nuotti ei enää soi.
    bool soi(Murtoluku aika) const noexcept;
    // Leikkaus kyselyn puoliksi avoimen aikavälin kanssa.
    // Tyhjät ja käänteiset aikavälit eivät leikkaa mitään.
    bool leikkaa(Murtoluku alku, Murtoluku loppu) const noexcept;
    // Kaikki neljä kenttää ovat samat.
    bool operator==(const Nuotti&) const noexcept = default;

private:
    Nuotti(Savel savel, Murtoluku alku, Murtoluku kesto, Aani aani) noexcept
        : savel_(savel), alku_(alku), kesto_(kesto), aani_(aani) {}
    Savel savel_;
    Murtoluku alku_;
    Murtoluku kesto_;
    Aani aani_;
};

} // namespace harmonia
