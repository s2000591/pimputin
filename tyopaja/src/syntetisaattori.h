#pragma once
// Äänen laskenta ilman äänilaitetta: kappale ja valittu soinnutus -> näytteitä.
//
// Laskenta on tilaton: jokaisen näytteen arvo riippuu vain ajasta ja soivista äänistä. Siksi
// soinnutuksen voi vaihtaa kesken toiston ilman napsahduksia tai jäljelle jääviä ääniä, ja
// sama funktio käy sekä toistoon että testeihin.

#include "kappale.h"

#include <vector>

namespace paja {

struct Aani {
    double alku;         // sekunteina kappaleen alusta
    double loppu;
    double taajuus;      // Hz
    double voimakkuus;
    bool melodia;        // melodialla kirkkaampi ja napakampi sointi kuin soinnuilla
};

constexpr int NAYTETAAJUUS = 44100;

double taajuus(int midi);
double rivinKesto(int tempo);      // yhden rivin (kuudestoistaosan) kesto sekunteina

// Kappaleen äänet valitulla versiolla. versio < 0: pelkkä melodia.
std::vector<Aani> aanet(const Kappale &kappale, int versio);

// Laskee n näytettä alkaen näytteestä `alku` (mono, -1..1). Jos silmukka > 0, aika kiertää
// sen pituisena (näytteinä).
void renderoi(const std::vector<Aani> &aanet, long long alku, int n, float *ulos, long long silmukka = 0);

} // namespace paja
