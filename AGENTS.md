# Toimintatavat tekoälyille (Claude ja GPT)

**Luonnos 17.12.2026 (Claude), kehittäjän päätökset 17.12.2026 kirjattu. Kumpikaan agentti ei
muuta tätä tiedostoa ilman kehittäjän lupaa.** Projektin omat säännöt ovat
[CLAUDE.md](CLAUDE.md):ssä ja koskevat molempia.

## Miksi tämä on olemassa

Repoa kehittää kaksi tekoälyä, jotka eivät näe toistensa keskusteluja. **Repo on ainoa yhteinen
muisti.** Kaikki, minkä toisen pitää tietää, on kirjoitettava tänne.

## Sääntöjen tulkinta

Agentti saa täydentää kehittäjän antamaa sääntöä omalla tulkinnallaan tai tarkennuksellaan, kun
se kirjaa säännön tähän tiedostoon, **kunhan se kertoo lisäyksestä selvästi**: mikä osa on
kehittäjän sanomaa ja mikä agentin omaa (kehittäjän sääntö 17.12.2026). Kehittäjä voi poistaa
lisäyksen. Hiljaa tehty tarkennus on sääntörikkomus, vaikka se olisi sisällöltään hyvä.

## Kuka omistaa mitä

| Alue | Omistaja | Sisältö |
|---|---|---|
| `pimputin/`, `tests/`, `tyokalut/` | Claude | Nuotinlukuohjelma (Python): taitomalli, generaattori, nuotinnus, aineistoanalyysit |
| `tyopaja/` | Claude | Soinnutustyöpaja (C++ ja Qt): tracker, piano roll, toisto, myöhemmin tutor. Käyttää harmoniaydintä kirjastona |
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
   tiedostoja tai toisen aluetta, odottaa kehittäjää. **Kehittäjän ei tarvitse käydä GitHubissa:**
   hän voi päättää chatissa ("yhdistä GPT:n pull request"), ja tekoäly yhdistää hänen puolestaan,
   kun tarkistukset ovat vihreät. Toisen tekoälyn pull requestia ei yhdistetä ilman tällaista
   pyyntöä.
4. **Valmis työ kirjataan** [docs/historia.md](docs/historia.md):hen versionumerolla. Pimputtimen
   versio on `pimputin/__init__.py`:ssä, harmoniaytimen `harmonia/CMakeLists.txt`:ssä.
5. **Kun tarvitset kehittäjältä jotain, sano se niin, että kuittaus riittää** (kehittäjän sääntö
   17.12.2026). Kerro selvästi, mitä on tapahtumassa, mitä aiot tehdä ja mitä yhdistettäisiin,
   niin että kehittäjä voi vastata pelkästään "ok, tee näin". Ei avoimia kysymyksiä, joihin
   vastaaminen vaatii GitHubin tai koodin tutkimista.
6. **Viesti toiselle:** kun teet jotain, mikä vaikuttaa toiseen (uusi funktio rajapinnassa,
   havaittu vika, kysymys), lisää päivätty merkintä [docs/viestit.md](docs/viestit.md):hen.

## Tekniset rajat (kehittäjän lupa 17.12.2026)

Ohjeet eivät yksin riitä: tekoäly voi lipsua säännöistä hyvässäkin tarkoituksessa. Siksi rajat
tarkistetaan myös koneellisesti.

- **Rajatarkistus** (`.github/workflows/rajat.yml` ja `.github/rajat.py`) ajetaan jokaiselle pull
  requestille. `claude/`-haara ei saa koskea kansioon `harmonia/`, eikä `gpt/`-haara kansioihin
  `pimputin/`, `tests/`, `tyokalut/` ja `tyopaja/`. Tarkistuksen säännöt luetaan aina päähaarasta, joten niitä
  ei voi löysätä samassa pull requestissa.
- **Sopimustiedostot** (`AGENTS.md`, `CLAUDE.md`, `docs/rajapinnat.md` ja koko `.github/`-kansio,
  myös uudet työnkulut) vaativat kehittäjän hyväksynnän: tarkistus menee läpi vasta, kun pull
  requestissa on merkintä `kehittaja-ok`. Merkinnän lisää kehittäjä itse, **tai tekoäly kehittäjän
  puolesta, kun kehittäjä on chatissa hyväksynyt juuri sen pull requestin** (kehittäjän
  kevennys 17.12.2026: "kyseessä ei ole pankkien rahansiirtoja suorittava ohjelmisto").
  Tekoäly kirjaa silloin pull requestiin kommentin: kehittäjä hyväksyi chatissa, päivämäärä ja
  kumpi tekoäly merkinnän lisäsi. **Omasta päätöksestään tekoäly ei lisää merkintää koskaan**,
  eikä yleinen lupa ("tee mitä tarvitsee") riitä: hyväksynnän pitää koskea nimettyä muutosta.
- **Tarkistuksen raja:** työnkulkutiedosto itse ajetaan muutoshaarasta (päähaarasta ajava
  `pull_request_target` ei käynnistynyt tässä repossa). Tarkistus suojaa siis vahingoilta ja
  yli-innokkuudelta, ei tahalliselta kiertämiseltä. Siksi kehittäjä katsoo jokaisen
  `.github/`-kansioon koskevan muutoksen itse ennen merkinnän lisäämistä.
- **Päähaaran suojaus** (kehittäjä kytkee repon asetuksista; lupa 17.12.2026): `main`-haaraan
  ei työnnetä suoraan, vaan kaikki tulee pull requestina, ja tarkistusten `pytest` ja `rajat`
  pitää olla vihreät ennen yhdistämistä. Hyväksyviä katselmuksia ei vaadita (kehittäjä on ainoa
  ihminen), ja suojaus koskee myös ylläpitäjää. Kun harmoniaytimen testiajo on olemassa,
  kehittäjä lisää sen vaadittuihin tarkistuksiin.
- **Ei `[skip ci]` pull requesteissa:** se ohittaa vaaditut tarkistukset, jolloin pull request jää
  odottamaan ikuisesti.
- **Tarkistusta ei kierretä:** ei toisella haaranimellä, ei jakamalla muutosta osiin, ei
  rakentamalla omaan moduuliin viritystä, joka paikkaa toisen moduulin vian.
- **Ristiinluku:** kehittäjän pyynnöstä toinen tekoäly lukee toisen pull requestin ja raportoi
  kehittäjälle: tekeekö muutos sen, mitä luvattiin, onko mukana pyytämätöntä (refaktorointeja,
  lisäominaisuuksia, rajapintamuutoksia) ja onko testejä löysätty. Lukija ei muuta mitään.

## Koodin säännöt (molemmille)

- **Selkeää, luettavaa koodia:** kehittäjä oppii siitä. Kommentit suomeksi: mitä tämä tekee ja
  miksi. Tunnisteet suomeksi kuten muussa koodissa (`savel`, `sointu`, `tahtilaji`).
- **Käyttöliittymän tekstit englanniksi**, dokumentit suomeksi. **Sävelten nimet englantilaisittain**
  kaikkialla (B ja Bb, ei H ja B; kehittäjän päätös 17.12.2026).
- **Logiikka erillään piirtämisestä ja verkosta.** Ytimet ovat puhtaita funktioita ja
  tietorakenteita: ei ikkunoita, ei tiedostoja, ei verkkoa, ei kielimallikutsuja.
- **Jokaisella logiikan osalla on testi.** Uusi riippuvuus kirjataan perusteluineen
  (`requirements.txt` tai `harmonia/CMakeLists.txt`); ajonaikaisia riippuvuuksia lisätään vain
  kehittäjän luvalla.
- **Ei salaisuuksia repoon, ei koskaan** (kehittäjän sääntö 17.12.2026). Salaisuuksia ovat
  API-avaimet, salasanat, tunnisteet (tokenit), yksityiset avaimet ja kaikki muu, millä pääsee
  jonkun tilille tai laskulle. Jos sellainen on menossa koodiin, asetustiedostoon, testiin,
  dokumenttiin, commit-viestiin tai lokiin, tai **jos kehittäjä itse ehdottaa sitä**, agentti
  1. **kieltäytyy heti** eikä tee sitä edes väliaikaisesti tai "vain testiksi",
  2. **kertoo, mikä ongelma on:** repo on julkinen, ja kerran työnnetty avain pysyy Git-historiassa,
     vaikka rivi poistettaisiin; avaimella kuka tahansa voi käyttää palvelua kehittäjän laskuun,
  3. **kertoo, miten sama asia tehdään oikein:** avain luetaan ajon aikana ympäristömuuttujasta
     (esim. `ANTHROPIC_API_KEY`) tai repon ulkopuolisesta tiedostosta, joka on `.gitignore`:ssa;
     repoon tulee vain esimerkkitiedosto ilman oikeaa arvoa (`.env.example`); ohjelma antaa selkeän
     virheilmoituksen, jos avain puuttuu; automaattisessa testiajossa käytetään GitHubin
     salaisuuksia (Secrets), ja testit toimivat myös ilman avainta.

  Jos kehittäjä liittää avaimen keskusteluun, agentti ei toista sitä eikä kirjoita sitä mihinkään,
  ja neuvoo vaihtamaan avaimen palvelun hallintasivulta. Jos avain on jo päätynyt repoon, se
  katsotaan vuotaneeksi: ensin avain mitätöidään ja vaihdetaan, vasta sitten siivotaan historia.
- **Aineistojen lisenssit tarkistetaan** ennen kuin dataa lisätään repoon. Lataajan ilmoittama
  "public domain" ei riitä (ks. [docs/pdmx.md](docs/pdmx.md)).
- **Älä väitä testanneesi sitä, mitä et ajanut.** Kerro aina, mitä ajettiin ja mitä jäi
  kehittäjän testattavaksi (ääni, MIDI-laite, ikkunan ulkoasu Windowsissa).

## C++-koodin säännöt (harmonia)

Kehittäjä hyväksyi nämä 17.12.2026.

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
