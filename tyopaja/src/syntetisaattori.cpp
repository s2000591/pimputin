#include "syntetisaattori.h"

#include "sointumerkki.h"

#include <cmath>

namespace paja {

namespace {
const double PII2 = 6.283185307179586;
// Äänen häntä nuotin loppumisen jälkeen (sekunteina), ettei loppu napsahda.
const double HANTA_MELODIA = 0.06;
const double HANTA_SOINTU = 0.12;
}

double taajuus(int midi)
{
    return 440.0 * std::pow(2.0, (midi - 69) / 12.0);
}

double rivinKesto(int tempo)
{
    return 60.0 / tempo / RIVIA_ISKUSSA;
}

std::vector<Aani> aanet(const Kappale &kappale, int versio)
{
    std::vector<Aani> tulos;
    const double rivi = rivinKesto(kappale.tempo);
    for (const MelodiaNuotti &n : kappale.nuotit())
        tulos.push_back(Aani{n.alku * rivi, (n.alku + n.kesto) * rivi, taajuus(n.savel.midi()), 0.30, true});
    for (const SointuJakso &j : kappale.jaksot(versio)) {
        const auto sointu = jasennaSointu(j.merkki);
        if (!sointu)
            continue;                         // tuntematon merkki ei soi (näkyy trackerissa punaisena)
        const std::vector<int> savelet = asettele(*sointu);
        for (std::size_t i = 0; i < savelet.size(); ++i) {
            const double voimakkuus = i == 0 ? 0.16 : 0.10;      // basso vähän muita vahvempi
            tulos.push_back(Aani{j.alku * rivi, (j.alku + j.kesto) * rivi, taajuus(savelet[i]), voimakkuus, false});
        }
    }
    return tulos;
}

void renderoi(const std::vector<Aani> &aanet_, long long alku, int n, float *ulos, long long silmukka)
{
    for (int i = 0; i < n; ++i) {
        long long nayte = alku + i;
        if (silmukka > 0)
            nayte %= silmukka;
        const double t = double(nayte) / NAYTETAAJUUS;
        double summa = 0.0;
        for (const Aani &a : aanet_) {
            const double hanta = a.melodia ? HANTA_MELODIA : HANTA_SOINTU;
            if (t < a.alku || t >= a.loppu + hanta)
                continue;
            const double ika = t - a.alku;
            // Verhokäyrä: nopea nousu, hidas hiipuminen, lyhyt häntä lopussa.
            const double nousu = a.melodia ? 0.004 : 0.015;
            double verho = std::min(1.0, ika / nousu) * std::exp(-(a.melodia ? 1.8 : 0.7) * ika);
            if (t > a.loppu)
                verho *= 1.0 - (t - a.loppu) / hanta;
            const double vaihe = PII2 * a.taajuus * ika;
            // Perustaajuus ja pari harmonista: melodialla enemmän kirkkautta.
            double aalto = std::sin(vaihe) + (a.melodia ? 0.40 : 0.22) * std::sin(2 * vaihe)
                           + (a.melodia ? 0.15 : 0.05) * std::sin(3 * vaihe);
            summa += a.voimakkuus * verho * aalto;
        }
        // Pehmeä rajoitin: monen äänen sointu ei leikkaudu rumasti.
        ulos[i] = float(std::tanh(summa));
    }
}

} // namespace paja
