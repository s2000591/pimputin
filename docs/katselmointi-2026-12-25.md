# Pimputtimen koodikatselmointi 25.12.2026

Kohteena oli [versio 586eba4](https://github.com/s2000591/pimputin/tree/586eba44fcdb1526fa0d1b4989f84008e1ac18d1), jossa Työpaja on versiossa 0.1.1 ja Harmonia versiossa 0.0.11.
Katselmoinnin teki GPT. Alla olevat kehitysehdotukset odottavat käyttäjäkokeiluja ja kehittäjän päätöksiä.

**Ensimmäisenä korjaisin tallennuksen ja kumoamisen.** Työpajan vahvin ominaisuus on
mahdollisuus kuunnella omia soinnutuksia rinnakkain ja kirjata havaintoja. Sekä kappaleen
että kuuntelumuistiinpanojen pitää säilyä myös virhetilanteissa.

## Työpajan havainnot ja tarkistustavat

Seuraavat havainnot perustuvat lähdekoodiin. Tarkistustavat ovat ehdotuksia tuleviksi
testeiksi. Qt-käyttöliittymää ei ajettu katselmoinnissa.

### 1. Tallennus voi hävittää edellisen tiedoston

[Pääikkunan tallennus](../tyopaja/src/paaikkuna.cpp#L280-L298) kirjoittaa väliaikaistiedoston
tarkistamatta kirjoitettua tavumäärää ja poistaa kohdetiedoston ennen uudelleennimeämistä.
Vajaa kirjoitus voi korvata ehjän tiedoston. Jos uudelleennimeäminen epäonnistuu poiston
jälkeen, vanha tiedosto on jo menetetty. Tavallinen Ctrl+S myös ohittaa paluuarvon.

**Korjausehdotus.** Käytä QSaveFile-luokkaa, tarkista kirjoitettu tavumäärä ja commit()-kutsun
onnistuminen. Merkitse työ tallennetuksi vasta onnistumisen jälkeen. Näytä virhe käyttäjälle
myös tallennettaessa vanhaan polkuun.

**Tarkistus.** Simuloi testihakemistossa erikseen vajaa kirjoitus ja lopullisen korvauksen
epäonnistuminen. Alkuperäisen tiedoston pitää säilyä tavulleen, muutosten näkyä tallentamattomina
ja käyttäjän voida yrittää uudelleen.

### 2. Trackerin kumoaminen voi poistaa myöhemmin kirjoitetut muistiinpanot

[Muistiinpanokenttä](../tyopaja/src/paaikkuna.cpp#L83-L89) päivittää versiota suoraan.
[Kumoa ja Tee uudelleen](../tyopaja/src/paaikkuna.cpp#L328-L373) palauttavat koko kappaleen
aiemmasta tilasta. Siinä voi olla vanhempi versio tekstistä.

**Tarkistus.** Muuta melodiasolua, kirjoita versiolle huomio, palauta kohdistus trackeriin
ja kumoa solumuutos. Tarkista huomion säilyminen myös tehtäessä muutos uudelleen.
Kokeile samaa kahdella versiolla. Ratkaise, kuuluvatko tekstimuutokset yhteiseen historiaan
vai rajataanko solukomennon vaikutus muutettuun soluun.

### 3. Sointumallien määritelmät ovat kahdessa paikassa

[Työpajan jäsennin](../tyopaja/src/sointumerkki.cpp) ja [Harmonian sanasto](../harmonia/src/sointu.cpp)
määrittelevät samat 30 mallia. [Vertailutesti](../tyopaja/tests/testit.cpp#L161-L188)
tarkistaa kirjoitettuja sävelluokkia useilla pohjasävelillä. Testi kannattaa säilyttää siirryttäessä
yhteen sanastoon. Työpajalle jäisi käyttäjän syötteen ja vaihtoehtoisten merkintätapojen käsittely.

### 4. Toiston kuormitus kasvaa koko kappaleen mukana

[Renderöinti](../tyopaja/src/syntetisaattori.cpp) tutkii jokaisella näytteellä myös jo päättyneet
ja vasta myöhemmin alkavat äänet. [Äänilähde](../tyopaja/src/soitin.cpp) varaa puskurin ja käyttää
lukkoa renderöinnin aikana. Kuultavia katkoksia ei ole todettu tässä katselmoinnissa.
Mittaa ensin lyhyen ja 64 tahdin pituisen, yhtä tiheän kappaleen kuormitus sekä versionvaihto
kesken toiston. Jos tarve näkyy mittauksissa, rajaa laskenta aktiivisiin ääniin ja niiden häntiin.

## Mitä nykyinen rakenne mahdollistaa?

### Työpaja ja oman harmonian tutkiminen

[Trackeri](../tyopaja/src/trackeri.cpp) ja [pianorulla](../tyopaja/src/pianorulla.cpp)
näyttävät samaa [kappaletta](../tyopaja/src/kappale.h). Yhteinen melodia tekee eri soinnutusten
vertailusta helppoa. F1–F8 vaihtaa soivaa versiota kesken toiston. [Tutorille vietävä teksti](../tyopaja/src/tutorteksti.cpp)
kokoaa mukaan käyttäjän huomiot ja melodiasävelten roolit. Käyttäjä päättää, miltä ratkaisu tuntuu.
Tutorin tehtävänä on auttaa selvittämään, mistä kuultu ero syntyy.

Nykyinen ruudukko on 4/4, yksi rivi vastaa kuudestoistaosaa ja pituus on 1–64 tahtia.
Melodia on yksiääninen. Basso määräytyy sointumerkistä ja ylä-äänet asetellaan ilman tietoa
edeltävän soinnun asettelusta. Sointua vaihdettaessa myös rekisteri voi siis muuttua niin paljon,
että kuulijan on vaikea erottaa harmonian ja äänten sijoittelun vaikutuksia.

**Ensimmäinen käyttäjäkoe.** Kirjoita oma lyhyt melodia, kopioi soinnutusversio ja muuta
yhtä kohtaa. Vaihda versioita toiston aikana. Kirjaa kuultu ero ennen tutorin analyysia.
Pystytkö osoittamaan pianorullasta, mikä ääni muuttui ja mikä pysyi paikallaan?

Jos tavoite on tutkia omaa melodiaa ja bassoa yhdessä, hyödyllisin seuraava kokeilu olisi
versioille yhteinen, sointumerkeistä riippumaton bassolinja. Sen jälkeen voisi tutkia väliäänten
asettelua ja näyttää intervallit myös puoliaskelina. Vihkon tapaiset nimetyt, taitettavat fraasit
ja tekstimuotoinen muokkaus kannattaa arvioida vasta käytännön kokeilujen perusteella.

### Harmonia

Ydin erottaa samalta kuulostavat kirjoitusasut, kuten G♯ ja A♭. Murtoluvut mahdollistavat
Työpajan ruudukkoa tarkemman ajan esittämisen. [Sointujen pisteytys](../harmonia/src/sopivat_soinnut.cpp)
huomioi muun muassa melodiasävelten keston tarkasteluvälillä, kirjoitusasun, sävellajin
ja tyylipainot. Osapisteiden perustelut ovat opetuksen kannalta arvokkaita.

Pisteet kuvaavat paikallista sopivuutta. Korkein pistemäärä ei vielä kerro, miten väliäänet
liikkuvat tai mihin fraasi on matkalla. Käyttöliittymässä kannattaa erottaa soinnun rakenne,
sen asettelu ja sen tehtävä ympäröivässä musiikissa. Työpajan nykyinen roolinäyttö käyttää
omaa jäsennintä. Se ei vielä esitä koko pisteytysanalyysia.

### Prima vista

Python-ohjelman [taitomalli](../pimputin/taito.py) painottaa harjoituksia muun muassa tarkkuuden,
vastausajan ja harjoittelutaukojen mukaan. Malli on erotettu piirtämisestä ja sen päätöksiä
voi tutkia paikallisesti. Painotusten pedagoginen toimivuus jää kokeiltavaksi. Seuraa erityisesti,
palaavatko vaikeat asiat sopivin välein ja säilyykö opittu harjoituskertojen välillä.

## Katselmoinnissa ajetut testit

| Kohde | Tulos |
|---|---|
| Harmonian C++-ydin Linuxissa, GCC ja C++20 | Kaikki seitsemän ajettua testiohjelmaa läpäistiin. Ne kattoivat sävelet, intervallit, sävellajit, ajan, soinnut, säveljoukot ja sointuehdotukset. |
| [Pythonin logiikkatestit](../tests/test_logiikka.py) | 40/40 testifunktiota läpäistiin suorilla kutsuilla ilman pytestiä. |
| JSON-rajapinta ja komentorivi | Ei ajettu. Ympäristöstä puuttui nlohmann/json. |
| Työpajan Qt-testit, käyttöliittymä ja äänentoisto | Ei ajettu. Ympäristöstä puuttuivat Qt 6 ja CMake. |

Harmonian testeissä käytiin läpi 139 876 järjestettyä sävelparia, kaikki 4 096 sävelluokkajoukkoa,
882 kelvollista sointumallin kirjoitusasua ja 135 kelvollista sävellajia. Tulokset koskevat
yllä yksilöityä versiota. Ne eivät kata Windows-käyttöä tai koko projektin testisarjaa.
