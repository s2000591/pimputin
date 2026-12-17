# Työpaja: soinnutustyöpaja

Yksi melodia, monta soinnutusta rinnakkain. Kirjoita melodia trackeriin, tee sille eri
soinnutusversioita, vaihda soivaa versiota kesken toiston ja kirjoita omin sanoin, miltä kukin
kuulostaa. Idea ja tausta: [docs/soinnutustyopaja.md](../docs/soinnutustyopaja.md).

Erillinen ohjelma Pimputtimesta (C++20 ja Qt 6). Käyttää harmoniaydintä (`../harmonia/`)
kirjastona. Käyttöliittymä englanniksi, koodin tunnisteet ja kommentit suomeksi.

## Haku ja käynnistys (Windows)

    pwsh tyopaja/scripts/hae-tyopaja.ps1

Hakee uusimman valmiin version kansioon `C:\dev\tyopaja`. Omat `.paja.json`-tiedostot kannattaa
tallentaa muualle, esimerkiksi Tiedostot-kansioon.

## Näppäimet

| Näppäin | Toiminto |
|---|---|
| `Z S X D C V G B H N J M ,` | Nuotit, valittu oktaavi (melodiasarake) |
| `Q 2 W 3 E R 5 T 6 Y 7 U I 9 O 0 P` | Nuotit, oktaavia ylempää |
| `1` tai `A` | Katko: nuotti loppuu tähän |
| `/` ja `*` | Oktaavi alas ja ylös (numeronäppäimistöltä) |
| kirjoita sointusarakkeessa, `Enter` | Sointumerkki, esim. `Am7`, `Fmaj7#11`, `G7/B`. `-` = hiljaisuus |
| `Välilyönti` | Toisto kursorin tahdin alusta, tai pysäytys |
| `F1`–`F8` | Soiva versio, myös kesken toiston |
| `Delete` | Tyhjennä solu |
| `Ctrl+T`, `Ctrl+D`, `Ctrl+R` | Uusi tyhjä versio, kopio nykyisestä, nimeä uudelleen |
| `Ctrl+Shift+C` | Copy for tutor: kaikki tekstinä leikepöydälle |
| `Ctrl+Z`, `Ctrl+Y` | Kumoa, tee uudelleen |

## Rakenne

- `src/kappale.*`: malli (melodia ja versiot ruudukossa) ja tallennus JSONiin.
- `src/sointumerkki.*`: sointumerkkien jäsennys. **Väliaikainen**, kunnes harmoniaytimessä on `Sointu`.
- `src/syntetisaattori.*`: äänen laskenta ilman tilaa, jotta sen voi testata ja versio voi vaihtua kesken.
- `src/tutorteksti.*`: Copy for tutor -teksti.
- `src/soitin.*`, `trackeri.*`, `pianorulla.*`, `paaikkuna.*`: ääni ulos ja ikkunat.
- `tests/testit.cpp`: testit. `tests/kuvaa.cpp`: ikkuna kuvaksi ilman näyttöä.

## Kääntäminen itse

    cmake -S tyopaja -B build -DCMAKE_BUILD_TYPE=Release
    cmake --build build --config Release
    ctest --test-dir build -C Release
