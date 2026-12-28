# Versiohistoria

## Harmonia v0.0.12: riippumaton vertailutyökalu (GPT, 18.12.2026)

- Music21-vertailu CLI:n kautta: Bachin koraalien soivat joukot,
  maskit, intervallivektorit, basso, sointutulkinnat ja intervallit.
- Valinnainen 4096 joukon vertailu ja vertailun apufunktioiden itsekoe.
- Aiemmat erot, lisenssirajaus ja 0.1.0:n hyväksymisehdot dokumentoitu.
- Ei musiikillisen ytimen toiminnallisia muutoksia. Aineistoajo ja
  lopullinen ristiinluku vielä tekemättä.

## Työpaja v0.1.1: tutor ei sävellä (Claude, 18.12.2026)

- **Copy for tutor -teksti korjattu** kehittäjän päätöksen mukaiseksi (tutor ei sävellä, ks.
  [rajapinnat.md](rajapinnat.md)): teksti pyytää nyt tutoria toimimaan opettajana, ei kirjoittamaan
  sointuja tai ehdottamaan vaihtoehtoja pyytämättä. Aiempi teksti pyysi 1–2 vaihtoehtoa.
- Työpajan käännös ei enää hae harmoniaytimen JSON-kirjastoa, jota työpaja ei käytä.

## Harmonia v0.0.11: JSON-takaisinluku ja laskentatarkkuus (GPT, 18.12.2026)

- Nykyisten analyysitulosten ja intervallien JSON-takaisinluku.
  Johdetut kentät, pistesummat ja sointuasteet tarkistetaan.
- Intervalli::luo hyväksyy vain toteutettavissa olevat erotukset.
- Tarkat roolikohtaiset kestojen summat, tarvittaessa järjestetty
  kompensoitu liukulukusumma. Ei muutoksia tyylipainoihin.
- Uudet kierros-, virhe- ja kestotestit, aiemmat testit ennallaan.

## Harmonia v0.0.10: valinnainen vajaa tunnistus (GPT, 18.12.2026)

- Täsmällinen tunnistus ennallaan oletuksena. Valinnainen vajaiden sointujen
  haku sallii vain mallissa merkityt poisjätöt, vähintään kolme sävelluokkaa.
- C7 ilman kvinttiä, G13 ilman kvinttiä, noonia ja undesimiä tunnistettavissa.
  Täydet osumat ensin, puuttuvat sävelet ja pisteiden perustelu mukana.
- Valinnainen enharmonisten kirjoitusasujen ryhmittely saman soivan pohjan
  ja mallin sisällä. Eri tulkinnat ja tasapisteiset kirjoitusasut säilyvät.
- JSON-asetukset, regressiot ja koko 4096 joukon tarkistukset.

## Harmonia v0.0.9: sointuehdotusten pisteytys (GPT, 18.12.2026)

- Clauden ristiinluvun perusteella kolme säädettävää tekijää: monimutkaisuus,
  melodian ulkopuoliset sointusävelet ja mallikohtaiset painot.
- Oletuksena vähintään yksi yhteinen soiva sävelluokka. Valinnainen
  vähimmäispisteraja ja tulosmäärän raja järjestyksen jälkeen.
- JSON-sovitin tukee uusia kenttiä; aiempi laskenta voidaan palauttaa
  nollapainoilla ja poistamalla suodatus.
- Vanhojen laskutestien odotukset säilyvät eksplisiittisillä vanhoilla
  painoilla. Uudet regressiot Clauden E–G- ja D-esimerkeille.
- Vajaat soinnut, enharmoninen ryhmittely ja liukulukusumma erikseen.

## Harmonia v0.0.8: JSON ja komentorivityökalu (GPT, 18.12.2026)

- Erillinen harmonia_json ja harmonia-cli. Skeema 1, rakenteiset virheet,
  stdin/stdout ja paluukoodit; seitsemän komentoa nykyisille toiminnoille.
- JSON-kirjasto nlohmann/json 3.11.3, MIT, SHA-256-lukittu FetchContent.
  Pelkkä harmoniaydin voidaan kääntää ilman kirjastoa.
- Syötetyyppien edestakaiset muunnokset, analyysitulosten JSON-kirjoitus.
  Tuntemattomat kentät, toistuvat avaimet ja tukemattomat rajoitteet hylätään.
- Sovittimen testit sekä oikean CLI-prosessin CTest-testit.
  Ei Python-integraatiota, analyysitulosten takaisinlukua eikä music21-vertailua vielä.


## Työpaja v0.1.0: soinnutustyöpajan ensimmäinen versio (Claude, 18.12.2026)

Uusi erillinen ohjelma kansiossa `tyopaja/` (C++20 ja Qt 6, kehittäjän päätös 18.12.2026).
Käyttää harmoniaydintä kirjastona: sävelet, kirjoitusasut ja sävellajit tulevat sieltä.

- **Tracker:** rivit ovat kuudestoistaosia. Melodia kirjoitetaan tietokoneen näppäimistöllä
  (Z S X D C… ja Q 2 W 3 E…), kirjoitusasu valitaan sävellajin mukaan (D-duurissa C#, F-duurissa Bb).
- **Soinnutusversiot rinnakkain:** jokainen versio on oma sarakkeensa, sointumerkit kirjoitetaan
  tekstinä (30 sovittua mallia, käännösbasso kauttaviivalla). Tuntematon merkki näkyy punaisena.
- **A/B-kuuntelu:** soiva versio vaihtuu F1–F8:lla kesken toiston, melodia jatkuu katkeamatta.
- **Piano roll** katseltavana näkymänä (melodia, soinnun sävelet ja basso), toistokohta näkyy.
- **Tilarivi** kertoo, mikä melodian sävel on soinnussa (pohjasävel, terssi… tai soinnun ulkopuolinen).
- **Muistiinpanot** jokaiselle versiolle omin sanoin.
- **Copy for tutor:** melodia, versiot, sävelten roolit ja muistiinpanot tekstinä leikepöydälle,
  liitettäväksi Claudelle tai GPT:lle. Ei API-yhteyttä eikä avaimia.
- Tallennus `.paja.json`-tiedostoon [rajapinnat.md](rajapinnat.md):n Soinnutus-muodon mukaisesti
  (ajat neljäsosina murtolukuina, sävelet kirjoitettuina). Kumoa ja tee uudelleen.
- Ääni lasketaan itse (ei näytteitä): toisto Qt Multimedian kautta.
- 18 testiä (malli, tallennus, sointumerkit, äänen laskenta, näppäily ikkunassa; jäsennin
  verrataan harmoniaytimen `Sointu`un kaikilla 30 mallilla). Windows-käännös
  ja paketti CI:ssä (`Tyopaja`-työnkulku), haku skriptillä `tyopaja/scripts/hae-tyopaja.ps1`.
- **Väliaikaista:** sointumerkkien jäsennys (`tyopaja/src/sointumerkki.cpp`) on työpajan oma.
  Harmoniaytimeen tuli `Sointu` samana yönä (0.0.5); työpaja siirtyy siihen seuraavassa versiossa.
- Ei vielä: MIDI-koskettimet, piano rollin muokkaus, suora tutor-yhteys, muut tahtilajit kuin 4/4.
## Harmonia v0.0.7: sopivat soinnut (GPT, 18.12.2026)

- Yhden aikavälin sointuehdotukset kaikista tuetuista sointumalleista.
- Jokaisen leikkaavan melodianuotin rooli, tarkka aikapeitto ja
  kirjoitusasun vastaavuus. Hajasävel on vain mahdollisuus.
- Muokattavat tyylipainot ja mallisanasto, valinnainen sävellaji,
  diatonisuus- ja perussävelrajoite; perusteltu deterministinen sijoitus.
- Testit aika- ja kirjoitusrajoille, tyylille, kaikille malleille ja
  virheellisille syötteille. Ei kokonaisen melodian soinnutusta eikä JSONia.


## Harmonia v0.0.6: säveljoukot ja sointujen tunnistus (GPT, 17.12.2026)

- Saveljoukko säilyttää alkuperäiset kirjoitetut sävelet ja rekisterit;
  12-bittinen sävelluokkajoukko, bassosävel ja kuusiosainen intervallivektori.
- Kaikki täsmälliset sointutulkinnat hyväksytystä 30 mallin sanastosta.
  Kirjoitusasun vastaavuus, perustellut pisteet ja vakaa järjestys.
  Puuttuvat-kenttä varattu, mutta vajaita osumia ei vielä hyväksytä.
- Nimeämättömät soinnit ja tyhjät joukot ovat kelvollisia tuloksia.
- Testit kaikille 4096 sävelluokkajoukolle ja kaikille tuetuille kirjoitetuille
  sointumalleille. Ei uusia riippuvuuksia, JSONia eikä harmonisointia.


## Harmonia v0.0.5: sointusanasto (GPT, 17.12.2026)

- Hyväksytyt 30 täsmällistä sointumallia, myös maj7#11 ja m11.
  Kanoninen mallitunniste; laatu, lisät ja kirjoitetut sävelluokat johdetaan.
- Sointumerkki, valinnainen basso, käännökset myös laajoille soinnuille.
  Sointuun kuulumaton basso ei ole käännös.
- Mallin sävelissä varaus tulevalle kvintin poisjättämiselle, ei vielä
  vajaita osumia eikä tunnistusalgoritmia.
- Testit kaikille 30 mallille ja 35 kirjoitetulle perussävelelle.
  Ei uusia riippuvuuksia, JSONia eikä säveljoukkoanalyysia.


## Harmonia v0.0.4: murtoluvut ja nuottien aika (GPT, 17.12.2026)

- Tarkat supistetut Murtoluku-arvot, positiivinen nimittäjä, myös negatiiviset
  erotukset. 32-bittiset kentät ja tarkistetut 64-bittiset laskut.
- Nuotti: kirjoitettu sävel, alku, positiivinen kesto ja SATB/mel-ääni.
  Puoliksi avoin aikaväli, loppu ja leikkaustarkistus. Tauot ovat nuottien puuttumista.
- Kanoninen murtoluvun teksti, vertailu, yhteen- ja vähennyslasku.
- Uusi CTest-testi: triolit, rajat, virhesyötteet, tarkka vertailu ja
  7 744 pientä murtolukuparia. Ei riippuvuuksia, JSONia eikä sointukoodia.


## Harmonia v0.0.3: asteikot ja sävellajit (GPT, 17.12.2026)

- Savellaji ja Aste: seitsemän diatonista moodia sekä harmoninen ja nouseva
  melodinen molli. Seitsemän kirjoitettua sävelluokkaa ja etumerkintä -7...7.
- Aste ja kromaattinen muunnos lasketaan kirjoitusasun mukaan, ei pelkän
  MIDI-korkeuden perusteella. Mollin korotetut asteet eivät muuta etumerkintää.
- Testit 19 nimetyllä asteikolla, virhesyötteillä ja kaikkien 35 perussävelen
  ja yhdeksän asteikon yhdistelmillä. Ei uusia riippuvuuksia.
- Sävellajiarvio, aika, nuotit, soinnut ja JSON eivät kuulu tähän erään.


## Harmonia v0.0.2: intervallit ja transponointi (GPT, 17.12.2026)

- Intervalli säilyttää allekirjoitetut diatonisen ja soivan erotuksen. Laatu,
  intervallinumero, poikkeama, moninkertaiset ylennykset/vähennykset ja nimi
  lasketaan niistä; ei erillistä suuntakenttää.
- Transponointi säilyttää kirjoitusasun ja hylkää MIDI-alueen tai kaksinkertaisen
  etumerkin rajojen ulkopuoliset tulokset.
- Abstrakti perinteinen konsonanssiluokitus; tyylikohtaiset säännöt myöhemmin.
- Oma CTest-testi; kaikki kelvollisten kirjoitusasujen järjestetyt parit sekä
  erilliset rajatapaukset. CMakeen varoitukset virheinä ja MSVC:n UTF-8.
- Ei uusia riippuvuuksia, JSONia, sointuja eikä sävellajeja tässä erässä.

## Harmonia v0.0.1: kirjoitettu sävel (GPT, 17.12.2026)

- PR #3 yhdistetty commitissa 4490e7f. C++20/CMake, Savel ja Savelluokka,
  kirjoitusasu, MIDI ja diatoninen indeksi; enharmonia ja syötteen validointi.
- Windows/MSVC, Linux/GCC, pytest ja rajat läpäisivät GitHubissa.
- Claude ristiinluki muutoksen ja vertasi 189 säveltä Pimputtimen nimesta-funktioon
  (tulokset täsmäsivät sen raportin mukaan).


## v0.3.0 (17.12.2026): oikeaa musiikkia, kädet yhdessä ja syy palata huomenna

Kehittäjän lupa 17.12.2026 ("toteuta vaan kaikki mitä tulee mieleen"). Taustat:
[pdmx.md](pdmx.md) ja [motivaatio.md](motivaatio.md).

**Rytmi ja tahtilajit (PDMX-aineiston mukaan)**
- **Rytmi kootaan lohkoista**, joiden järjestys ja yleisyys tulevat 12 813 nuotinnetusta
  pianokappaleesta. Kahdeksan tasoa: kokonuotit ja puolinuotit, neljäsosat, kahdeksasosat,
  **tauot**, **iskun jälkeen alkava kahdeksasosa**, pisteellinen neljäsosa, kuudestoistaosat,
  pisteellinen kahdeksasosa ja sekakuviot. Jokainen lohko on oma asiansa taitomallissa, joten
  heikot rytmit tulevat useammin.
- **Tahtilajit 3/4, 2/4 ja 6/8** (Tab: auto / 4/4 / 3/4 / 6/8 / 2/4). 3/4 ja 2/4 avautuvat
  neljäsosien, 6/8 kahdeksasosien myötä. Metronomi ja laskutahti tahtilajin mukaan.
- Nuotinnus piirtää tahtilajin, tauot, kuudestoistaosat (kaksoispalkit ja tyngät), pisteelliset
  kahdeksasosat ja 6/8:n kolmen ryhmät.
- Siirtymätaulut nyt PDMX:stä (GiantMIDI varalla): enemmän askelliikettä, kuten nuottipaperilla.

**Kädet yhdessä (Hands, F12)**
- Oikea käsi diskantti- ja vasen bassoviivastolla, neljä vaihetta: sama rytmi, vasen pitää,
  kaksi yhtä vastaan, itsenäiset kädet. Vaihe avautuu, kun edellinen sujuu.
- Samaan aikaan alkavat nuotit soitetaan yhdessä (sama aikaikkuna kuin soinnuilla); vasen käsi
  arvotaan niin, että se soi enimmäkseen hyvin oikean kanssa.
- Toimii myös Rhythm-tilassa: kohta on oikein vasta, kun molemmat kädet osuivat.

**Oikeat katkelmat (Pieces, F11)**
- 97 vapaan pianokappaleen alkua (Beyer, Czerny, Duvernoy, Bach, Mozart, Beethoven, Satie ...),
  kukin 8 tai 4 tahtia, ruutu kerrallaan. Soitetaan ne kädet, joiden nuottiavain on päällä.
- **Katkelmat avautuvat taitojen mukaan** (sävellaji ja nopeimmat nuottiarvot) ja ilmoitetaan
  avautuessaan. Enter: sama uudestaan, välilyönti: seuraava. 90 % oikein ensimmäisellä = opittu.
- **Yllätys:** hyvän putken aikana seuraava tehtävä voi olla oikea katkelma kesken harjoittelun.

**Sävellajin värit (Colours, Backspace)** (kehittäjän idea 17.12.2026)
- Nuotit, joita etumerkintä ylentää tai alentaa, omalla värillään (ylennetyt ja alennetut eri
  värein), samoin etumerkinnän merkit. Off / on / learn; learn näyttää värit vain sävellajeissa,
  jotka eivät vielä suju, ja ne häipyvät itsestään.

**Vaikeuden säätö**
- **Kaksi ikkunaa:** pitkä (30) ohjaa uuden määrää, lyhyt reagoi heti. Kolmen virheen jälkeen
  tulee varmasti onnistuvaa, kahdeksan onnistumisen jälkeen uutta. Helpotus on hiljainen.
- **Unohtaminen:** jokaisella asialla on kestävyys päivinä. Tauon yli muistunut asia pysyy
  jatkossa pidempään, heti perään toistettu kasvattaa vain vähän, virhe puolittaa.
- **Yksi uusi asia kerrallaan:** vasta avatussa sävellajissa rytmi on kaksi tasoa helpompi.
- Fraasin pituus (2 tai 4 tahtia) ja Rhythm-tilan tempo (auto, Home) säätyvät onnistumisen mukaan.
- **Lämmittely:** kerran alussa neljä tehtävää jo hallitusta aineistosta.
- Bassoavaimen alue ulottuu alusta asti D4:ään, ja vasemman käden oktaaviote tulee useammin.

**Edistyminen ja palkitsevuus**
- **Onnistumisputki** (Streak) ja pieni nouseva merkkiääni joka viidennellä. Virhe nollaa hiljaa.
- **Omat ennätykset:** ilmoitus, kun nuotti löytyy selvästi nopeammin kuin koskaan.
- **Viikkotavoite:** neljä harjoituspäivää viikossa, pisteet yläpalkissa.
- **Kerran yhteenveto** viiden minuutin kohdalla (End milloin vain): kesto, tarkkuus, selvin
  parannus, avautuneet asiat.
- **Uudet pimputusäänet** avautuvat matkan varrella: Bell (60 harjoitusta), Organ (150),
  Chip (300), Glass (500). Shift+F8 vaihtaa.
- **Stats-sivu 2 (Journey, F4 uudestaan):** harjoitukset päivittäin, katkelmat, nopeimmat nuotit
  ja unohtumassa olevat asiat.
- **Tapahtumaloki** (`pimputin-loki.jsonl` tallennuksen vieressä): jokainen yritys omalla
  rivillään, jotta taitomalli voidaan myöhemmin laskea uudestaan.

**Muuta**
- Ikkuna 1280 x 800, yläpalkissa kaksi nappiriviä. Ilmoitukset näytetään jonossa.
- Vanha tallennus (v0.2.0) muunnetaan: rytmitaso "pisteelliset" on nyt taso 5, ja vanhat
  tahtikohtaiset rytmitilastot nollautuvat (uudet ovat lohkokohtaisia). Muu säilyy.
- `tests/giant_demo.py` poistettu (vertasi vanhaa sääntögeneraattoria, jota ei enää ole).
- 51 testiä.

## v0.2.0 (17.12.2026): opittu generaattori ja soiton analyysi

Kehittäjän lupa 17.12.2026 ("voidaan alkaa heti tekemään", rohkealla kädellä). Tausta:
[giantmidi.md](giantmidi.md).

- **Generaattori oppi oikeasta pianomusiikista:** liike arvotaan GiantMIDI-aineistosta lasketuilla
  siirtymätauluilla (viisi vaikeustasoa). Diskantissa melodian liike, **bassoavaimessa bassolinjan**
  (kvartit, kvintit, oktaavit, heiluribasso). Taitomallin painot ja loppu perussäveleen kuten ennen.
- **Kuviot taitomallissa:** neljän nuotin muodot (scale up/down, neighbour, turn, thirds, leap,
  repeat, mixed) ovat omia asioitaan: ohjelma oppii, mitkä muodot luetaan heikosti, ja tarjoaa niitä.
- **Otteet (Chords, F7):** kahden äänen intervallit (terssi, kvartti, kvintti, seksti, oktaavi) ja
  kolmisoinnut perusmuodossa sekä 1. ja 2. käännöksenä. Nimet näkyvät ("Am chord (1st inversion)").
  Soinnun äänten samanaikaisuus näytetään millisekunteina pianistien vertailuarvon kanssa.
- **Mollisävellajit:** järjestys C, G, Am, F, Em, D, Dm, Bb, Gm, A, Eb, Bm, Cm (luonnollinen molli).
- **Keski-C:n alue heti alussa** molemmilla avaimilla (diskantti C4–F5, basso G2–C4).
- **Virheiden luokittelu:** viereinen kosketin, viiva/väli yhdellä ohi, väärä oktaavi, luettu
  toisen avaimen mukaan, etumerkki unohtui, kaukana. Lyhyt vihje heti virheen jälkeen, ja
  yleisin yksittäinen sekaannus tilastoissa.
- **Epäröintikartta:** reaktioaika ja osumat lukutilanteittain (askel, terssi, hyppy, toisto,
  apuviiva, etumerkki).
- **Ajoitus:** rytmiharjoituksen jälkeen kiirehtiminen / laahaaminen (keskiarvo ms) ja hajonta;
  tilastoissa jakaumakuva.
- **Read ahead (F10, 0–3):** soitettava nuotti ja sitä seuraavat peitetään, joten ne pitää lukea
  etukäteen. Onnistuminen tilastoihin.
- **Tauon ehdotus:** jos tarkkuus on pudonnut selvästi session parhaasta (aikaisintaan 10 min
  kohdalla, enintään kerran 10 minuutissa, yksi rauhallinen rivi).
- **Stats** kolmessa sarakkeessa: Weakest, Reading (epäröinti, virhetyypit), Progress ja Timing.
- Tallennusmuoto ennallaan (uudet kentät valinnaisia). 21 testiä.

## v0.1.0 (17.12.2026): ensimmäinen versio

Kehittäjän lupa 17.12.2026 ("voit aloittaa"). Ks. [suunnitelma.md](suunnitelma.md).

- **Tilat:** Note (yksi nuotti tai sointu, reaktioaika), Melody (2–4 tahdin fraasi, kohdistin etenee
  oikeasta nuotista), Rhythm (metronomi, tahdin laskutahti, jokainen nuotti pisteytetään: ajallaan
  ±90 ms, etuajassa/myöhässä ±220 ms, muuten ohi), Stats (heikoimmat asiat, eteneminen,
  koskettimisto väritettynä sen mukaan, miten kukin sävel sujuu).
- **Nuottiavaimet:** diskantti, basso tai molemmat (kaksoisviivasto aaltosulkeella), F5/F6.
- **Soinnut** valinnaisena (F7): sävellajin omat kolmisoinnut perusmuodossa; sävelten pitää alkaa
  150 ms sisällä toisistaan.
- **Nuotinnus** Bravura-fontilla: avaimet, sävellajin etumerkit, tahtilaji, apuviivat, etumerkit ja
  palautusmerkit, pisteelliset nuotit, kahdeksasosaparit palkilla. Väärin soitettu sävel näkyy
  punaisena nuotinpäänä, ja oikea kosketin vihreänä koskettimistossa.
- **Taitomalli:** jokaiselle nuotille avaimittain, soinnulle, sävellajille ja rytmisolulle liukuva
  osumatarkkuus ja reaktioaika; heikot ja uudet arvotaan useammin; haaste säätyy kohti 80 %:n
  onnistumista. Alueet avautuvat järjestyksessä (viivasto → apuviivat → laaja ääniala; sävellajit
  C, G, F, D, Bb, A, Eb; rytmit kokonuotit → neljäsosat → kahdeksasosat → pisteelliset), kun
  nykyinen on hallussa eikä yksikään sen nuotti ole selvästi heikko.
- **Generaattori:** askelliikettä, hypyn jälkeen paluu askeleella, fraasi päättyy perussäveleen
  ilman isoa loppuhyppyä, tahdit aina täynnä.
- **Ääni:** oma syntetisoitu pimputus (F8) ja metronomin naksutus, lasketaan taustalla valmiiksi.
- **Syöte:** MIDI (mido + python-rtmidi, aikaleima MIDI-säikeessä), varalla PC-näppäimistö.
- **Tallennus:** `%APPDATA%\Pimputin\pimputin.json`, kirjoitus väliaikaistiedoston kautta;
  rikkinäinen tiedosto siirretään talteen.
- 15 logiikan testiä (pytest), kuvakaappaustyökalu `tests/kuvaa.py`.
