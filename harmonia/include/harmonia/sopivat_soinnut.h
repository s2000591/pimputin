#pragma once

#include "harmonia/nuotti.h"
#include "harmonia/savellaji.h"
#include "harmonia/sointu.h"
#include "harmonia/perustelu.h"
#include <map>

namespace harmonia {

// Tämän erän tyylidata: ei vielä äänenkuljetuksen tai funktion sääntöjä.
// Painot ovat muokattavissa, eivät musiikkiteorian yleispäteviä vakioita.
struct Tyyli {
    std::string nimi = "vapaa";
    // Tyhjä optional = kaikki 30 mallia; tyhjä lista = ei malleja.
    std::optional<std::vector<Sointumalli>> sallitut_mallit;
    double sointusavel = 1.0;
    double enharmoninen_sointusavel = 0.5;
    double mahdollinen_hajasavel = -1.0;
    double savellajin_ulkopuolinen = -0.25;
    // Jokaisesta kolmanteen säveleen nähden ylimääräisestä mallisävelestä.
    double monimutkaisuus = -0.08;
    // Jokaisesta soinnun soivasta sävelluokasta, jota melodiassa ei esiinny.
    double melodian_ulkopuolinen_sointusavel = -0.02;
    // Mallikohtainen lisäpaino; puuttuva malli = 0. Oletus on kokeilu,
    // ei sääntö siitä, mitkä soinnut ovat musiikillisesti parempia.
    std::map<Sointumalli,double> mallipainot{{Sointumalli::kvintti,-0.06},
        {Sointumalli::sus2,-0.03},{Sointumalli::sus4,-0.03}};
};

// Vain yhden harmonisen aikavälin rajoitteet.
// Myöhemmin JSON-sovitin hylkää tuntemattomat rajoiteavaimet.
struct Sointurajoitteet {
    bool vain_diatoniset = false; // Edellyttää annettua sävellajia.
    std::optional<Savelluokka> perus; // Esim. vain C-pohjaiset ehdotukset.
    // Oletuksena vaaditaan vähintään yksi soiva yhteinen sävelluokka.
    bool vaadi_sointusavel = true;
    std::optional<double> vahimmaispisteet; // Sisältää myös tasarajan.
    std::optional<std::size_t> enintaan; // Rajataan vasta pistejärjestyksen jälkeen; 0 = ei tuloksia.
};

enum class MelodianRooli { pohja, terssi, kvintti, lisasavel, mahdollinen_hajasavel };

struct NuotinRooli {
    Nuotti nuotti;
    Murtoluku aikapeitto; // Leikkaus kyselyvälin kanssa.
    MelodianRooli rooli;
    std::optional<int> sointuaste; // Esim. #11 -> 11, ei-jäsen -> tyhjä.
    bool kirjoitusasu_tasmaa; // Epätosi myös hajasävelelle.
    bool operator==(const NuotinRooli&) const noexcept = default;
};

struct Sointuehdotus {
    Sointu sointu;
    double pisteet;
    std::vector<Perustelu> perustelut;
    std::vector<NuotinRooli> roolit;
    bool operator==(const Sointuehdotus&) const noexcept = default;
};

enum class Sointuehdotusvirhe {
    ei_virhetta, virheellinen_aika, aikapeitto_ei_mahdu,
    virheellinen_tyyli, savellaji_puuttuu, virheelliset_rajoitteet
};

struct Sointuehdotukset {
    Sointuehdotusvirhe virhe = Sointuehdotusvirhe::ei_virhetta;
    std::vector<Sointuehdotus> ehdotukset;
};

// Esim. E4 ja G4 neljäsosan kestoilla C-duurissa -> mm. C, Em ja Am7.
// Jokainen leikkaava nuotti arvioidaan; ei kontekstittomia pidätys- tai
// kulkusävelväitteitä. Painot kerrotaan aikapeitolla suhteessa kyselykestoon.
// Ei sävellajipisteytystä ilman sävellajia. Tauko -> onnistunut tyhjä lista.
// Virheessä ei osittaista tulosta. Palauttaa perusmuotoisia sointuja.
// Tyylipainot ohjaavat järjestystä; oletuksena täysin osumattomat soinnut
// jätetään pois. Enintään-raja leikkaa vasta järjestetyn listan.
Sointuehdotukset sopivat_soinnut(std::span<const Nuotti> melodia,
    std::optional<Savellaji> savellaji, Murtoluku alku, Murtoluku kesto,
    const Tyyli& tyyli, const Sointurajoitteet& rajoitteet = {});

} // namespace harmonia
