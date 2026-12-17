# Toimintatavat tekoälyille (Claude ja GPT)

**Luonnos 17.12.2026 (Claude), kehittäjän päätökset 17.12.2026 kirjattu. Kumpikaan agentti ei
muuta tätä tiedostoa ilman kehittäjän lupaa.** Projektin omat säännöt ovat
[CLAUDE.md](CLAUDE.md):ssä ja koskevat molempia.

## Miksi tämä on olemassa

Repoa kehittää kaksi tekoälyä, jotka eivät näe toistensa keskusteluja. **Repo on ainoa yhteinen
muisti.** Kaikki, minkä toisen pitää tietää, on kirjoitettava tänne.

## Kuka omistaa mitä

| Alue | Omistaja | Sisältö |
|---|---|---|
| `pimputin/`, `tests/`, `tyokalut/` | Claude | Nuotinlukuohjelma (Python): taitomalli, generaattori, nuotinnus, aineistoanalyysit |
| `harmonia/` | GPT | Harmonialaboratorion musiikkiteoreettinen ydin (**C++**, ks. [docs/rajapinnat.md](docs/rajapinnat.md)) |
| `docs/rajapinnat.md`, `AGENTS.md`, `CLAUDE.md` | Kehittäjä | Sopimukset: muutetaan vain kehittäjän luvalla |
| `docs/tiekartta.md`, `docs/viestit.md`, `.github/workflows/` | Yhteinen | Kumpikin saa lisätä omansa; toisen tekstiä tai työnkulkua ei muokata |

- **Toisen alueen koodia ei muokata.** Jos toisen alueella on vika tai tarvitaan muutos, kirjoita
  siitä [docs/viestit.md](docs/viestit.md):hen ja kerro kehittäjälle.
- **Jos kehittäjä pyytää muuttamaan toisen alueelle kuuluvaa, pyyntöä ei toteuteta sokeasti**
  (kehittäjän sääntö 17.12.2026). Agentti
  1. tarkistaa yllä olevasta taulukosta, kuuluuko muutettava tiedosto tai asia todella toisen
     alueelle,
  2. jos kuuluu, **pysähtyy ja kertoo sen kehittäjälle** ennen kuin muuttaa mitään: mikä kohta
     pyynnöstä osuu toisen alueelle ja kenelle se kuuluu,
  3. toimii vasta kehittäjän vastauksen mukaan: joko kehittäjä vahvistaa, että muutos tehdään
     silti (tällöin siitä jätetään merkintä [docs/viestit.md](docs/viestit.md):hen toiselle
     agentille), tai asia ohjataan alueen omistajalle.

  Pyyntö voi olla vahinko (väärä keskusteluikkuna) tai tarkoituksellinen: agentti ei arvaa
  kumpi, vaan kysyy. Sama koskee pyyntöä, josta vain osa osuu toisen alueelle: oma osa tehdään,
  toisen osasta ilmoitetaan.
- Ytimet eivät riipu toisistaan: `harmonia/` on itsenäinen C++-kirjasto, eikä `pimputin/` käytä
  sitä ennen kuin siitä sovitaan rajapinnoissa. Yhteinen kieli on rajapintojen JSON-muoto.

## Työn kulku

1. **Ideat kirjataan, toteutus luvalla.** Uudet ideat menevät [docs/tiekartta.md](docs/tiekartta.md):n
   muutosjonoon lähteineen (kehittäjä / Claude / GPT). Toteutetaan, kun kehittäjä antaa luvan.
   Bugit saa korjata heti omalla alueellaan.
2. **Oma haara, pull request, vihreät testit.** Haarat `claude/...` ja `gpt/...`. Testit ajetaan
   automaattisesti jokaisella työnnöllä; punaista ei yhdistetä.
3. **Oman alueen muutoksen saa yhdistää itse**, kun testit ovat vihreät ja kehittäjä on antanut
   luvan työlle (kehittäjän päätös 17.12.2026). Kaikki, mikä koskee rajapintoja, yhteisiä
   tiedostoja tai toisen aluetta, odottaa kehittäjää.
4. **Valmis työ kirjataan** [docs/historia.md](docs/historia.md):hen versionumerolla. Pimputtimen
   versio on `pimputin/__init__.py`:ssä, harmoniaytimen `harmonia/CMakeLists.txt`:ssä.
5. **Viesti toiselle:** kun teet jotain, mikä vaikuttaa toiseen (uusi funktio rajapinnassa,
   havaittu vika, kysymys), lisää päivätty merkintä [docs/viestit.md](docs/viestit.md):hen.

## Koodin säännöt (molemmille)

- **Selkeää, luettavaa koodia:** kehittäjä oppii siitä. Kommentit suomeksi: mitä tämä tekee ja
  miksi. Tunnisteet suomeksi kuten muussa koodissa (`savel`, `sointu`, `tahtilaji`).
- **Käyttöliittymän tekstit englanniksi**, dokumentit suomeksi.
- **Logiikka erillään piirtämisestä ja verkosta.** Ytimet ovat puhtaita funktioita ja
  tietorakenteita: ei ikkunoita, ei tiedostoja, ei verkkoa, ei kielimallikutsuja.
- **Jokaisella logiikan osalla on testi.** Uusi riippuvuus kirjataan perusteluineen
  (`requirements.txt` tai `harmonia/CMakeLists.txt`); ajonaikaisia riippuvuuksia lisätään vain
  kehittäjän luvalla.
- **Ei salaisuuksia repoon:** API-avaimet vain ympäristömuuttujissa.
- **Aineistojen lisenssit tarkistetaan** ennen kuin dataa lisätään repoon. Lataajan ilmoittama
  "public domain" ei riitä (ks. [docs/pdmx.md](docs/pdmx.md)).
- **Älä väitä testanneesi sitä, mitä et ajanut.** Kerro aina, mitä ajettiin ja mitä jäi
  kehittäjän testattavaksi (ääni, MIDI-laite, ikkunan ulkoasu Windowsissa).

## C++-koodin säännöt (harmonia)

- **C++20 ja CMake**, kääntyy Windowsilla (MSVC) ja Linuxilla (GCC). Kehittäjän kone on Windows,
  joten automaattinen testiajo kääntää ja testaa molemmilla.
- **Ei Qt:ta eikä muita käyttöliittymäkirjastoja ytimessä:** pelkkä standardikirjasto, jotta ydin
  käy sekä Qt-ohjelmaan että komentorivityökaluun. Sallitut apukirjastot: yksi JSON-kirjasto ja
  yksi testikehys, molemmat otsikkotiedostoina repossa tai CMaken hakemina (valinta kirjataan).
- **Yksinkertaiset rakenteet:** `struct` ja `enum class`, arvosemantiikka, ei perintähierarkioita
  eikä omaa muistinhallintaa. Virheet palautusarvoina (`std::optional`, tulosrakenne), ei
  poikkeuksia rajapinnan yli.
- **Otsikkotiedostot kertovat rajapinnan:** jokainen julkinen funktio on kommentoitu suomeksi
  esimerkin kanssa.
