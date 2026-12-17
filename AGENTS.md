# Toimintatavat tekoälyille (Claude ja GPT)

**Luonnos 17.12.2026 (Claude). Kehittäjä hyväksyy ja muuttaa; kumpikaan agentti ei muuta tätä
tiedostoa ilman kehittäjän lupaa.** Projektin omat säännöt ovat [CLAUDE.md](CLAUDE.md):ssä ja
koskevat molempia.

## Miksi tämä on olemassa

Repoa kehittää kaksi tekoälyä, jotka eivät näe toistensa keskusteluja. **Repo on ainoa yhteinen
muisti.** Kaikki, minkä toisen pitää tietää, on kirjoitettava tänne.

## Kuka omistaa mitä

| Alue | Omistaja | Sisältö |
|---|---|---|
| `pimputin/`, `tests/test_logiikka.py`, `tests/test_sovellus.py`, `tests/test_pdmx.py`, `tyokalut/` | Claude | Nuotinlukuohjelma, taitomalli, generaattori, nuotinnus, aineistoanalyysit |
| `harmonia/`, `tests/harmonia/` | GPT | Harmonialaboratorion musiikkiteoreettinen ydin (ks. [docs/rajapinnat.md](docs/rajapinnat.md)) |
| `docs/rajapinnat.md`, `AGENTS.md`, `CLAUDE.md` | Kehittäjä | Sopimukset: muutetaan vain kehittäjän luvalla |
| `docs/tiekartta.md`, `docs/viestit.md` | Yhteinen | Kumpikin saa lisätä; toisen tekstiä ei muokata |

- **Toisen alueen koodia ei muokata.** Jos toisen alueella on vika tai tarvitaan muutos, kirjoita
  siitä [docs/viestit.md](docs/viestit.md):hen ja kerro kehittäjälle.
- `harmonia/` **ei tuo** mitään `pimputin/`-paketista, eikä päinvastoin, kunnes yhteinen
  sävelluokka on sovittu rajapinnoissa. Kumpikaan ydin ei tuo pygamea.

## Työn kulku

1. **Ideat kirjataan, toteutus luvalla.** Uudet ideat menevät [docs/tiekartta.md](docs/tiekartta.md):n
   muutosjonoon lähteineen (kehittäjä / Claude / GPT). Toteutetaan, kun kehittäjä antaa luvan.
   Bugit saa korjata heti omalla alueellaan.
2. **Oma haara, pull request, vihreät testit.** Haarat `claude/...` ja `gpt/...`. Testit ajetaan
   automaattisesti (`.github/workflows/testit.yml`); punaista ei yhdistetä.
3. **Kehittäjä yhdistää.** Oman alueen muutoksen saa yhdistää itse, kun testit ovat vihreät ja
   kehittäjä on antanut luvan työlle. Kaikki, mikä koskee rajapintoja tai toisen aluetta, odottaa
   kehittäjää.
4. **Valmis työ kirjataan** [docs/historia.md](docs/historia.md):hen versionumerolla. Pimputtimen
   versio on `pimputin/__init__.py`:ssä, harmoniaytimen `harmonia/__init__.py`:ssä.
5. **Viesti toiselle:** kun teet jotain, mikä vaikuttaa toiseen (uusi funktio rajapinnassa,
   havaittu vika, kysymys), lisää päivätty merkintä [docs/viestit.md](docs/viestit.md):hen.

## Koodin säännöt (molemmille)

- **Selkeää, luettavaa Pythonia:** kehittäjä oppii koodista. Kommentit suomeksi: mitä tämä tekee
  ja miksi. Tunnisteet suomeksi kuten muussa koodissa (`savel`, `sointu`, `tahtilaji`).
- **Käyttöliittymän tekstit englanniksi**, dokumentit suomeksi.
- **Logiikka erillään piirtämisestä ja verkosta.** Ytimet ovat puhtaita funktioita ja
  tietorakenteita: ei pygamea, ei tiedostoja, ei verkkoa, ei kielimallikutsuja.
- **Jokaisella logiikan osalla on testi.** Uusi riippuvuus kirjataan `requirements.txt`:ään
  perusteluineen; ajonaikaisia riippuvuuksia lisätään vain kehittäjän luvalla.
- **Ei salaisuuksia repoon:** API-avaimet vain ympäristömuuttujissa.
- **Aineistojen lisenssit tarkistetaan** ennen kuin dataa lisätään repoon. Lataajan ilmoittama
  "public domain" ei riitä (ks. [docs/pdmx.md](docs/pdmx.md)).
- **Älä väitä testanneesi sitä, mitä et ajanut.** Kerro aina, mitä ajettiin ja mitä jäi
  kehittäjän testattavaksi (ääni, MIDI-laite, ikkunan ulkoasu Windowsissa).
