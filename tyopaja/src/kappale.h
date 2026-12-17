#pragma once
// Työpajan malli: yksi melodia ja sille useita soinnutusversioita.
//
// Kaikki on trackerin ruudukossa: rivi on kuudestoistaosa, neljä riviä on isku ja 16 riviä tahti
// (4/4). Melodian solussa on nuotti, katko tai ei mitään; nuotti soi seuraavaan nuottiin tai
// katkoon asti, kuten trackereissa. Sointusarakkeessa solussa on sointumerkki tekstinä, ja sointu
// soi seuraavaan merkkiin asti.
//
// Sävelet ovat harmoniaytimen kirjoitettuja säveliä (harmonia::Savel): G# ja Ab pysyvät erillään.

#include "harmonia/savel.h"
#include "harmonia/savellaji.h"

#include <QJsonObject>
#include <QString>
#include <QStringList>

#include <optional>
#include <vector>

namespace paja {

constexpr int RIVIA_ISKUSSA = 4;
constexpr int RIVIA_TAHDISSA = 16;
// Sointusarakkeen merkki, joka lopettaa soinnun (hiljaisuus seuraavaan sointuun asti).
inline const QString SOINTUKATKO = QStringLiteral("-");

struct Solu {
    enum class Tyyppi { Tyhja, Nuotti, Katko };
    Tyyppi tyyppi = Tyyppi::Tyhja;
    std::optional<harmonia::Savel> savel;      // vain kun tyyppi == Nuotti
    bool operator==(const Solu &) const = default;
};

// Yksi soinnutus samalle melodialle: se, mitä kuunnellaan ja verrataan.
struct Versio {
    QString nimi;
    std::vector<QString> soinnut;              // yksi teksti per rivi; tyhjä = edellinen jatkuu
    QString muistiinpanot;                     // omat sanat siitä, miltä tämä kuulostaa
    bool operator==(const Versio &) const = default;
};

struct MelodiaNuotti {
    harmonia::Savel savel;
    int alku;      // rivi
    int kesto;     // riveinä
};

struct SointuJakso {
    QString merkki;
    int alku;
    int kesto;
};

struct Kappale {
    QString nimi = QStringLiteral("Untitled");
    int tempo = 90;                            // neljäsosaa minuutissa
    int tahteja = 4;
    QString perus = QStringLiteral("C");       // sävellajin perussävel kirjoitettuna
    harmonia::Asteikko asteikko = harmonia::Asteikko::duuri;
    std::vector<Solu> melodia;
    std::vector<Versio> versiot;

    Kappale();
    int rivit() const { return tahteja * RIVIA_TAHDISSA; }
    // Muuttaa pituutta; lyhennettäessä lopusta putoava sisältö häviää.
    void asetaTahteja(int uusi);
    std::optional<harmonia::Savellaji> savellaji() const;

    void asetaNuotti(int rivi, const harmonia::Savel &savel);
    void asetaKatko(int rivi);
    void tyhjenna(int rivi);
    void asetaSointu(int versio, int rivi, const QString &merkki);
    // Uusi tyhjä versio tai kopio olemassa olevasta. Palauttaa uuden indeksin.
    int lisaaVersio(const QString &nimi, int kopioitava = -1);

    // Melodia nuotteina kestoineen (katkot ja kappaleen loppu päättävät nuotin).
    std::vector<MelodiaNuotti> nuotit() const;
    // Version soinnut jaksoina (katkomerkki päättää soinnun).
    std::vector<SointuJakso> jaksot(int versio) const;

    // Tallennusmuoto noudattaa docs/rajapinnat.md:n Soinnutus-rakennetta: ajat neljäsosina
    // murtolukutekstinä ("3/2"), sävelet kirjoitettuina ("F#4").
    QJsonObject jsoniksi() const;
    static std::optional<Kappale> jsonista(const QJsonObject &json, QString *virhe = nullptr);

    bool operator==(const Kappale &) const = default;
};

// Esimerkkikappale ensimmäistä käynnistystä varten: sama melodia kahdella soinnutuksella.
Kappale esimerkki();

// Valitsee MIDI-sävelelle kirjoitusasun sävellajin mukaan: asteikon sävelet asteikon omalla
// nimellä, muut ylennyksinä ylennyssävellajeissa ja alennuksina alennussävellajeissa.
std::optional<harmonia::Savel> kirjoita(int midi, const std::optional<harmonia::Savellaji> &laji);

// Rivimäärä neljäsosina murtolukutekstinä: 6 riviä -> "3/2". Ja takaisin (virheestä -1).
QString murtona(int rivit);
int riveiksi(const QString &murto);

QString asteikonNimi(harmonia::Asteikko a);            // rajapinnan JSON-nimi, esim. "harmoninen molli"
QStringList asteikkojenNimet();
// Englanninkielinen nimi käyttöliittymään ("harmonic minor").
QString asteikonNayttonimi(harmonia::Asteikko a);
std::optional<harmonia::Asteikko> asteikkoNimesta(const QString &nimi);
std::optional<harmonia::Savelluokka> luokkaNimesta(const QString &nimi);   // "F#", "Bb"

} // namespace paja
