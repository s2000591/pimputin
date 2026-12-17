#pragma once

#include "harmonia/intervalli.h"
#include "harmonia/saveljoukko.h"
#include "harmonia/sopivat_soinnut.h"
#include <nlohmann/json.hpp>

namespace harmonia {
using Json = nlohmann::json;

// Sovittimen syöterakenteet. Virheellisestä arvosta tyhjä.
// Esim. "F#4", "F#", "3/2", {"savel":"E5","alku":"0","kesto":"1","aani":"mel"}.
std::optional<Savel> savel_jsonista(const Json& arvo);
std::optional<Savelluokka> savelluokka_jsonista(const Json& arvo);
std::optional<Murtoluku> murtoluku_jsonista(const Json& arvo);
std::optional<Nuotti> nuotti_jsonista(const Json& arvo);
// Esim. {"perus":"A","asteikko":"harmoninen molli"}.
std::optional<Savellaji> savellaji_jsonista(const Json& arvo);
// Esim. {"perus":"A","malli":"m7","basso":"G"}.
std::optional<Sointu> sointu_jsonista(const Json& arvo);
// Esim. {"nimi":"oma","sallitut_mallit":["duuri","m"],"sointusavel":2}.
std::optional<Tyyli> tyyli_jsonista(const Json& arvo);
// Esim. {"vain_diatoniset":true,"perus":"C"}; tuntematon avain hylätään.
std::optional<Sointurajoitteet> rajoitteet_jsonista(const Json& arvo);

// Tulosten takaisinluku. Esim. intervalli {"askelero":2,"puolisavelet":3};
// annetut johdetut kentät tarkistetaan.
std::optional<Intervalli> intervalli_jsonista(const Json& arvo);
// Esim. {"tekija":"sointusavel","paino":1.0}; äärellinen paino.
std::optional<Perustelu> perustelu_jsonista(const Json& arvo);
// Esim. tunnista_sointu-komennon tuloslistan yksittäinen alkio.
std::optional<Sointuehdokas> sointuehdokas_jsonista(const Json& arvo);
// Esim. analysoi_saveljoukko-komennon koko tulos; tarkistetaan uudelleen.
std::optional<Saveljoukko> saveljoukko_jsonista(const Json& arvo);
// Esim. sointuehdotuksen roolit-listan alkio, aikapeitto > 0.
std::optional<NuotinRooli> nuotinrooli_jsonista(const Json& arvo);
// Esim. sopivat_soinnut-komennon tuloslistan alkio.
std::optional<Sointuehdotus> sointuehdotus_jsonista(const Json& arvo);
// Esim. {"salli_vajaat":true}, puuttuvat asetukset oletusarvoilla.
std::optional<Tunnistusasetukset> tunnistusasetukset_jsonista(const Json& arvo);
Json jsoniksi(const Tunnistusasetukset& arvo);

// Kanoninen JSON-esitys. Esimerkit vastaavat yllä olevia syötteitä.
// Soinnun johdetut kentät ovat mukana, eikä merkkiä jäsennetä.
Json jsoniksi(const Savel& arvo);
Json jsoniksi(const Savelluokka& arvo);
Json jsoniksi(const Murtoluku& arvo);
Json jsoniksi(const Nuotti& arvo);
Json jsoniksi(const Savellaji& arvo);
Json jsoniksi(const Sointu& arvo);
Json jsoniksi(const Tyyli& arvo);
Json jsoniksi(const Sointurajoitteet& arvo);
// Intervalli: askelero, puolisavelet, asteet, laatu ja muut johdetut tiedot.
Json jsoniksi(const Intervalli& arvo);
// Tulostyypit: esim. tunnista_sointu palauttaa listan Sointuehdokkaita.
Json jsoniksi(const Perustelu& arvo);
Json jsoniksi(const Sointuehdokas& arvo);
Json jsoniksi(const Saveljoukko& arvo);
Json jsoniksi(const NuotinRooli& arvo);
Json jsoniksi(const Sointuehdotus& arvo);

// Yksi skeeman 1 pyyntö -> yksi vastaus {schema:1,ok:...,tulos/virhe}.
// Esim. aja_json("tunnista_sointu", R"({"schema":1,"savelet":["C4","E4","G4"]})").
// Virhetilanne ei päästä JSON-poikkeuksia rajapinnan yli.
Json aja_json(std::string_view toiminto, std::string_view pyynto);

} // namespace harmonia
