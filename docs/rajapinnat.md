# Rajapinnat: harmoniaydin, käyttöliittymä ja tutor

**Luonnos 17.12.2026 (Claude), kehittäjän päätökset 17.12.2026 kirjattu.** Tausta:
[soinnutustyopaja.md](soinnutustyopaja.md). Toimintatavat: [AGENTS.md](../AGENTS.md).

Tavoite: harmoniaydin (`harmonia/`, GPT), käyttöliittymä (tracker ja piano roll, myöhemmin) ja
tutor (kielimalli API:n kautta) voidaan tehdä erikseen, koska ne puhuvat toisilleen vain tässä
kuvattujen tietorakenteiden ja funktioiden kautta.

## Kehittäjän päätökset (17.12.2026)

- **Harmoniaydin kirjoitetaan suoraan C++:lla**, ei ensin Pythonilla.
- **Sama repo:** ydin tulee kansioon `harmonia/`.
- **Agentti saa yhdistää oman alueensa muutoksen itse**, kun testit ovat vihreät.
- **Ensimmäinen osa:** `Savel`, `Intervalli`, `Sointu`, `tunnista_sointu` ja `sopivat_soinnut`.

```
  koskettimet / tracker / piano roll
              │  Nuotti-listat
              ▼
        harmonia-ydin  ◄────── tutor kutsuu samoja funktioita työkaluina (JSON)
              │  Sointu, Analyysi, Havainto
              ▼
   toisto, nuottikuva (Verovio), tallennus
```

## Periaatteet

1. **Ydin on puhdas:** ei ikkunoita, ei tiedostoja, ei verkkoa, ei kielimallia. Sama syöte antaa
   aina saman tuloksen.
2. **Kaikki kulkee JSON:na.** Jokaisella tietorakenteella on muunnos JSON:ksi ja takaisin
   (`jsoniksi()`, `jsonista()`). Sama muoto käy tallennukseen, tutorin työkalukutsuihin ja
   testeihin, ja se on ainoa asia, jonka Python-puoli ja C++-puoli jakavat.
3. **Kirjoitusasu säilyy.** Gis ja As ovat eri säveliä alusta loppuun. MIDI-numero lasketaan
   sävelestä, ei koskaan toisin päin ilman sävellajia.
4. **Epävarmuus näkyy.** Analyysi palauttaa vaihtoehdot järjestyksessä, ei yhtä totuutta.
5. **Ajat ovat neljäsosia murtolukuina** (oma pieni `Murtoluku`: osoittaja ja nimittäjä,
   supistettuna): neljäsosa = 1, kahdeksasosa = 1/2, trioli = 1/3. JSON:ssa tekstinä (`"3/2"`).
   Pimputin käyttää liukulukuja; muunnos tehdään rajalla.

## Toteutus C++:lla

```
harmonia/
  CMakeLists.txt          kirjasto, komentorivityökalu ja testit; versionumero täällä
  include/harmonia/       julkiset otsikot: savel.h, intervalli.h, sointu.h, savellaji.h,
                          soinnutus.h, analyysi.h, json.h
  src/                    toteutus
  tyokalu/                harmonia-cli: lukee JSON-pyynnön, tulostaa JSON-vastauksen
  testit/                 yksikkötestit (C++)
  vertailu/               Python-skriptit, jotka vertaavat harmonia-cli:n tuloksia music21:een
```

- **Kirjasto** `harmonia` on se, minkä käyttöliittymä (Qt) myöhemmin linkittää.
- **`harmonia-cli`** on sama ydin komentoriviltä: `harmonia-cli tunnista_sointu < pyynto.json`.
  Sitä käyttävät vertailutestit, Python-kokeilut ja aluksi myös tutor (työkalukutsu = yksi
  cli-kutsu). Näin ydintä voi käyttää ennen kuin käyttöliittymää on olemassa.
- Alla tietorakenteet on kuvattu kielestä riippumatta. C++:ssa ne ovat `struct`eja ja
  `enum class`eja nimiavaruudessa `harmonia`; tekstiarvot (esim. `"duuri"`) ovat JSON-muoto,
  koodissa vastaava luettelotyyppi.

## Tietorakenteet

### Savel
Kirjoitettu sävel. Muuttumaton ja vertailtava.

| Kenttä | Tyyppi | Esimerkki |
|---|---|---|
| `kirjain` | `"C"`…`"B"` (englantilaiset nimet, B = suomalainen H) | `"F"` |
| `muunnos` | kokonaisluku −2…2 | `1` (ylennys) |
| `oktaavi` | kokonaisluku, C4 = keski-C | `4` |

Lasketut: `midi` (66), `savelluokka` (0–11), `diatoninen` (oktaavi × 7 + kirjaimen indeksi, sama
kuin Pimputtimen `Paikka.diatoninen`), `nimi` (`"F#4"`). Tekstistä: `savel_nimesta("Bb3")`
(palauttaa tyhjän, jos teksti ei ole sävel).
JSON: `"F#4"`.

Ilman oktaavia sama on `Savelluokka` (`"F#"`): sointujen perussävelet ja sävellajit.

### Intervalli
Kahden sävelen väli: `asteet` (1 = priimi, 3 = terssi, 8 = oktaavi) ja `puolisavelet`. Lasketut:
`laatu` (`"suuri"`, `"pieni"`, `"puhdas"`, `"ylinouseva"`, `"vähennetty"`), `nimi` (`"pieni seksti"`),
`konsonanssi` (`"täydellinen"`, `"epätäydellinen"`, `"dissonanssi"`).
Ylinouseva kvartti ja vähennetty kvintti ovat eri intervalleja, vaikka puolisävelet ovat samat.

### Nuotti
Yksi ääni ajassa: `savel`, `alku`, `kesto` (neljäsosina) ja `aani` (`"S"`, `"A"`, `"T"`, `"B"` tai
`"mel"` melodialle ilman satsia). Tauko on nuottien puuttumista, ei oma olionsa.
JSON: `{"savel": "E5", "alku": "0", "kesto": "1", "aani": "S"}`.

### Savellaji
`perus` (`Savelluokka`) ja `asteikko` (`"duuri"`, `"luonnollinen molli"`, `"harmoninen molli"`,
`"melodinen molli"`, `"doorinen"`, `"fryyginen"`, `"lyydinen"`, `"miksolyydinen"`). Lasketut:
`etumerkit` (−7…7), `savelluokat`, `aste(savel)` (1–7 ja muunnos, esim. alennettu 6).
JSON: `{"perus": "A", "asteikko": "harmoninen molli"}`.

### Sointu
| Kenttä | Sisältö |
|---|---|
| `perus` | `Savelluokka` |
| `laatu` | `"duuri"`, `"molli"`, `"vähennetty"`, `"ylinouseva"`, `"sus4"`, `"sus2"` |
| `lisat` | lista: `"7"`, `"maj7"`, `"6"`, `"9"`, `"b9"`, `"11"`, `"13"` … |
| `basso` | `Savelluokka` tai tyhjä (käännös tai urkupiste) |

Lasketut: `savelluokat`, `merkki` (`"Am7/G"`), `kaannos` (0–3). JSON: merkin lisäksi kentät auki
kirjoitettuina, jotta tutorin ei tarvitse jäsentää sointumerkkejä.

### Soinnutus
Yksi versio melodian harmoniasta: se, mitä kuunnellaan ja verrataan.

```json
{
  "nimi": "Välidominanteilla",
  "savellaji": {"perus": "C", "asteikko": "duuri"},
  "tahtilaji": "4/4",
  "melodia": [ {"savel": "E5", "alku": "0", "kesto": "1", "aani": "mel"} ],
  "soinnut": [ {"alku": "0", "kesto": "2", "sointu": { "merkki": "C", "…": "…" }} ],
  "aanet":   [ {"savel": "C3", "alku": "0", "kesto": "2", "aani": "B"} ],
  "muistiinpanot": "kehittäjän omat sanat tunnelmasta"
}
```

`aanet` on valinnainen: pelkkä sointurivi riittää soinnutustyöpajaan, neliääninen satsi tarvitsee
kaikki äänet.

### Havainto
Tarkistimen löytö. Tutor selittää näitä, joten ne ovat koneluettavia, eivät valmista proosaa.

| Kenttä | Sisältö |
|---|---|
| `tyyppi` | `"rinnakkaiskvintti"`, `"rinnakkaisoktaavi"`, `"peitetty kvintti"`, `"äänet ristissä"`, `"ääniala"`, `"väli liian suuri"`, `"johtosävel purkamatta"`, `"septimi purkamatta"`, `"kahdennus"`, `"hajasävel"` … |
| `vakavuus` | `"virhe"`, `"huomio"`, `"tyyliseikka"` |
| `alku` | hetki neljäsosina |
| `aanet` | mitä ääniä koskee, esim. `["S", "B"]` |
| `savelet` | asianomaiset sävelet |
| `tyyli` | missä tyylissä sääntö pätee (`"koraali"`, `"vapaa"` …) |

### Analyysi
Yhden soinnun tulkinta sävellajissa: `sointu`, `savellaji`, `aste` (`"V7/V"`, `"bVI"`, `"iv"`),
`funktio` (`"toonika"`, `"subdominantti"`, `"dominantti"`, `"välidominantti"`, `"lainasointu"`,
`"kromaattinen"`), `varmuus` (0–1) ja `perustelu` (lyhyt avainsana, ei proosaa). Funktiot
palauttavat aina **listan vaihtoehtoja** varmimmasta alkaen.

## Ytimen funktiot

Nämä ovat samalla tutorin työkalut: jokainen ottaa ja palauttaa JSON:ksi muuttuvia rakenteita.

| Funktio | Syöte | Tulos |
|---|---|---|
| `tunnista_sointu(savelet)` | sävelet (kirjoitettuina) | lista `Sointu`-vaihtoehtoja |
| `arvioi_savellaji(nuotit)` | melodia tai satsi | lista `(Savellaji, varmuus)` |
| `analysoi(soinnutus)` | `Soinnutus` | jokaiselle soinnulle lista `Analyysi`-vaihtoehtoja |
| `tarkista(soinnutus, tyyli)` | `Soinnutus`, jossa `aanet` | lista `Havainto` |
| `sopivat_soinnut(melodia, savellaji, alku, kesto, rajoitteet)` | melodian kohta | lista `Sointu` + mitä melodian sävel on soinnussa (pohja, terssi, kvintti, lisäsävel, hajasävel) |
| `soinnuta(melodia, savellaji, tyyli, rajoitteet)` | melodia | lista `Soinnutus`-ehdotuksia, keskenään erilaisia |
| `asettele(soinnutus, tyyli)` | sointurivi + melodia | `Soinnutus`, jossa neliääniset `aanet` |
| `vertaa(a, b)` | kaksi `Soinnutus`ta | missä kohdissa ja miten ne eroavat (A/B-kuuntelun selitystä varten) |
| `jannite(soinnutus)` | `Soinnutus` | luku jokaiselle soinnulle: dissonanssi ja etäisyys toonikasta |

`rajoitteet` on sanakirja: esim. `{"soinnut_enintaan": 3, "basso": "laskeva", "sallitut": ["diatoninen", "välidominantti"]}`.

## Mitä ydin ei tee

- Ei soita, piirrä eikä tallenna: ne ovat käyttöliittymän asioita.
- Ei päätä tunnelmasta. `jannite` on mitattava suure; sen, miltä sointu tuntuu, päättää kehittäjä
  (oma harmoninen sanakirja on käyttöliittymän ja tallennuksen asia).
- Ei kutsu kielimallia. Tutor kutsuu ydintä, ei päinvastoin.

## Testaus

- Jokaisella funktiolla omat yksikkötestit `harmonia/testit/`:ssä (ajetaan CTestillä).
- **Vertailu music21:een Bachin koraaleilla** (`harmonia/vertailu/`): Python-skripti ajaa samat
  soinnut ja satsit `harmonia-cli`:n ja music21:n läpi ja vertaa soinnun tunnistusta, sävellajin
  arviota ja rinnakkaiskvinttien löytämistä. music21 on vain tämän vertailun riippuvuus.
- **Automaattinen testiajo** kääntää ja testaa ytimen Windowsilla ja Linuxilla jokaisella
  työnnöllä (oma työnkulku `.github/workflows/harmonia.yml`, GPT lisää sen ensimmäisen koodin
  mukana). Pimputtimen Python-testit pysyvät omassa työnkulussaan.
- Enharmoniset parit (Gis/As, ylinouseva kvartti / vähennetty kvintti, saksalainen sekstisointu /
  dominanttiseptimi) omina testeinään, koska ne ovat koko rakenteen syy.

## Avoimet päätökset (kehittäjälle)

1. **Sävelten nimet käyttöliittymässä:** englantilaiset (B, Bb) kuten Pimputtimessa vai
   suomalaiset (H, B)? Ytimessä ja JSON:ssa käytetään englantilaisia; näyttömuoto on
   käyttöliittymän asia ja voidaan tehdä valittavaksi.
2. **Pimputtimen C++-siirto:** kun se tehdään, Pimputin voi käyttää ytimen `Savel`-rakennetta
   suoraan. Siihen asti Pimputin (Python) ja ydin (C++) eivät jaa koodia.
