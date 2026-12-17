# PDMX: mitä nuotinnetuista pianokappaleista saatiin irti (17.12.2026)

PDMX (Long ym. 2024, [Zenodo 15571083](https://zenodo.org/records/15571083), **CC BY 4.0**, lähde
mainittava) on 254 077 MuseScore-sivustolta kerättyä MusicXML-partituuria. Toisin kuin GiantMIDI
([giantmidi.md](giantmidi.md)), nämä ovat **nuotinnettuja**: oikeat tahdit, nuottiarvot, sävellajit
ja kädet omilla viivastoillaan. Juuri ne puuttuivat GiantMIDIsta.

Työkalut: [tyokalut/pdmx/](../tyokalut/pdmx/) (itse aineisto ei ole repossa: PDMX.csv 225 Mt,
mxl.tar.gz 1,9 Gt). Tulostaulukot ohjelman käyttöön: `pimputin/data/pdmx.json` ja
`pimputin/data/pdmx_katkelmat.json`.

## Mitä otettiin mukaan

| Rajaus | Kappaleita |
|---|---|
| Koko aineisto | 254 077 |
| Ei lisenssiristiriitaa (`no_license_conflict`) | 222 856 |
| + ei kopioita (`deduplicated`), piano (MIDI-ohjelma 0), ei laulun sanoja | 32 403 |
| + oikeasti kaksi viivastoa, molemmilla nuotteja, vähintään 4 täyttä tahtia | **12 813** |

Yhteensä 577 643 täyttä tahtia ja 8,2 milj. nuottia. Loput 19 590 eivät täyttäneet ehtoja;
tyypillinen tapaus on yhden viivaston melodia, jossa soitin on merkitty pianoksi (syitä ei eritelty).

**Varaukset:**
- Aineisto on harrastajien nuotintamaa: klassista 55 %, luokittelematonta 30 %, loput kansan-,
  elokuva-, pop- ja rock-sovituksia. Mukana on paljon virsiä ja neliäänistä satsia kahdella viivastolla.
- **Lisenssitieto on lataajan oma ilmoitus.** "Public domain" -merkinnällä löytyy selvästi
  suojattuja nykykappaleita. Tilastoihin tämä ei vaikuta, mutta katkelmiin kelpuutettiin vain
  säveltäjät, jotka ovat kuolleet yli 70 vuotta sitten (ks. alla).
- Sävellajin moodi (duuri/molli) puuttuu 92 %:sta tiedostoja, joten sävellajit ovat alla
  etumerkintöinä, eivät duureina ja molleina.
- Tahtikuvioiden kattavuusluvut ovat hieman yläkanttiin: jokaisesta kappaleesta tallennettiin
  vain 40 yleisintä tahtikuviota.

## Vaikeustasot

Viisi tasoa (viidennekset) samalla ajatuksella kuin GiantMIDIssa: piirteiden sijalukujen keskiarvo.
Piirteet: iskutiheys, moniäänisyys, tilapäiset etumerkit, triolit, kuudestoistaosien osuus, hyppyjen
osuus, ääniala ja sävellajin etumerkkien määrä. PDMX:n oma `complexity`-sarake (0–3) tukee jakoa:
complexity 3 -kappaleista 378 / 390 osui vaikeimpaan tasoon ja complexity 2 -kappaleista 71 %
kahteen vaikeimpaan. Sarake itse on liian karkea käytettäväksi: arvoja on neljä, ja arvon 0
kappaleet jakautuvat kaikille tasoille, eli 0 tarkoittaa osin "ei tietoa".

| | Taso 0 | Taso 1 | Taso 2 | Taso 3 | Taso 4 |
|---|---|---|---|---|---|
| Iskuja per neljäsosa (kädet yhteensä) | 1,9 | 2,2 | 2,4 | 2,7 | 3,4 |
| Tilapäisiä etumerkkejä nuoteista | 2,4 % | 3,3 % | 4,0 % | 5,4 % | 10,2 % |
| Iskuja, joissa 16-osia tai nopeampaa | 1,7 % | 4,9 % | 9,6 % | 15 % | 23 % |
| Etumerkkejä sävellajissa keskimäärin | 1,1 | 1,8 | 2,1 | 2,3 | 2,5 |

## Tulokset

### Tahtilajit ja sävellajit
- **4/4 56 %, 3/4 20 %, 6/8 8 %, 2/4 6 %**, 2/2 3 %, 6/4 2 %, 9/8 1,6 %, 12/8 0,9 %. Jakauma on lähes
  sama kaikilla tasoilla. Pimputin tuntee nyt vain 4/4:n, eli 3/4 ja 6/8 puuttuvat.
- Tahtilaji vaihtuu kesken kappaleen 51 %:ssa ja sävellaji 9 %:ssa. Tahtilajin vaihdoksia on näin
  paljon osin siksi, että virsissä fermaatit ja vajaat tahdit on nuotinnettu tahtilajin vaihdoksina.
- Etumerkinnät: ei etumerkkejä 19 %, yksi ylennys 14 %, yksi alennus 12 %, 2b 11 %, 3b 11 %, 4b 9 %,
  2# 9 %. **Helpoimmalla tasolla** ei etumerkkejä 34 %, 1# 21 %, 1b 17 %, 2# 9 %, 2b 6 %: sama
  järjestys kuin Pimputtimen nykyinen C, G, F, D, Bb.

### Rytmisolut (yhden iskun sisältö)
Merkintä: iskujen paikat iskun alusta neljäsosina. `0` = yksi nuotti iskulla, `0 1/2` = kaksi
kahdeksasosaa, `~` = ääni soi edelliseltä iskulta, `-` = tauko.

**Kun isku on neljäsosa (2/4, 3/4, 4/4), oikea käsi, kaikki tasot:**
`0` 33 %, `0 1/2` 20 %, `~` 14 %, `-` 10 %, `1/2` (tauko tai sidos + kahdeksasosa) 6 %,
`0 1/4 1/2 3/4` (neljä 16-osaa) 5 %, `0 3/4` (pisteellinen 8-osa + 16-osa) 3 %, `0 1/3 2/3`
(trioli) 1,5 %, `0 1/2 3/4` 1,3 %.
- **Viisi solua kattaa helpoimmalla tasolla 96 %** kaikista iskuista ja kymmenen 99,6 %.
  Vaikeimmalla tasolla viisi kattaa 74 % ja kolmekymmentä 98 %.
- Solu `1/2` (isku alkaa hiljaisuudella tai sidoksella) on yleisempi kuin 16-osat. Se puuttuu
  Pimputtimen rytmitasoista kokonaan, samoin tauot.

**Kun isku on pisteellinen neljäsosa (6/8, 9/8, 12/8), oikea käsi:**
`0 1/2 1` (kolme 8-osaa) 26 %, `0` 19 %, `0 1` (neljäsosa + 8-osa) 17 %, `-` 7 %, `~` 5 %, kuusi
16-osaa 5 %. Vasemmalla kädellä helpoimmalla tasolla `0` on yleisin (38 %).

**Kokonaiset tahdit, 4/4, helpoin taso, oikea käsi:** tyhjä tahti 13 %, neljä neljäsosaa 12 %,
yksi pitkä ääni koko tahdin 7 %, kahdeksan 8-osaa 5 %, kaksi puolinuottia 5 %. 30 yleisintä tahtikuviota kattaa noin
70 % (3/4:ssa noin 93 %). Vasemmalla kädellä neljä neljäsosaa 16 %, yksi pitkä ääni 15 %, tyhjä 14 %,
kaksi puolinuottia 8 %.

### Käsien yhteispeli
Iskukohdista **47 % on yhteisiä** (molemmat kädet iskevät), 30 % vain oikean ja 23 % vain vasemman.
Helpoimmalla tasolla yhteisiä on 56 % ja vaikeimmalla 39 %.

Iskuittain (mitä kädet tekevät saman iskun aikana):

| | Taso 0 | Taso 2 | Taso 4 |
|---|---|---|---|
| Sama rytmi molemmilla | 39 % | 44 % | 25 % |
| Eri rytmit yhtä aikaa | 13 % | 20 % | 42 % |
| Oikea soittaa, vasen pitää tai on tauolla | 15 % | 11 % | 12 % |
| Vasen soittaa, oikea pitää tai on tauolla | 10 % | 10 % | 12 % |
| Kumpikaan ei iske (pitkät äänet, tauot) | 23 % | 15 % | 9 % |

- **Vaikeus on nimenomaan käsien eri rytmejä:** osuus kolminkertaistuu helpoimmasta vaikeimpaan,
  kun taas "toinen käsi lepää" pysyy samana.
- Yleisimmät parit helpoimmalla tasolla (oikea | vasen): `0 | 0` 29 %, `- | -` 11 %, `~ | ~` 10 %,
  `0 | ~` 5 %, `0 1/2 | 0 1/2` 5 %, `0 1/2 | 0` 5 %, `~ | 0` 4 %, `0 1/2 | ~` 4 %.
  Ensimmäinen eri rytmien pari on siis **kaksi 8-osaa neljäsosaa vasten**, ja 6/8:ssa
  `0 1/2 1 | 0` (kolme 8-osaa pisteellistä neljäsosaa vasten, 14 %).
- Liike peräkkäisten yhteisten iskujen välillä: sama suunta 33 %, toinen käsi paikallaan 29 %,
  vastaliike 28 %, molemmat paikallaan 10 %. Helpoimmalla tasolla sama suunta 40 % ja vastaliike 20 %.

### Melodian ja basson liike (viivastoaskelina, ei arvattu sävellajia)
- **Oikean käden ylin ääni:** toisto 16 %, sekunti 41 %, terssi 18 %, kvartti 9 %, kvintti 5 %,
  seksti 4 %, septimi 1,6 %, oktaavi tai enemmän 5 %. Helpoimmalla tasolla sekunti 48 % ja kvartti tai suurempi
  15 %. GiantMIDIssa sekunteja oli 36 %: nuotinnetussa aineistossa askelliike on selvästi
  yleisempää, koska litteroinnissa "ylin ääni" hyppii säestyksen ja melodian välillä.
- **Vasemman käden alin ääni:** toisto 23 %, sekunti 19 %, terssi 15 %, kvartti 12 %, kvintti 11 %,
  **oktaavi tai enemmän 14 %**. Helpoimmalla tasolla toisto 30 % ja sekunti 26 %. Tulos vahvistaa
  GiantMIDIn: basso liikkuu eri tavalla kuin melodia.
- Siirtymätaulut tasoittain ovat `pdmx.json`:ssa samassa muodossa kuin `giantmidi.json`:ssa
  (`mel`, `bas`), joten generaattori voi vaihtaa lähdettä suoraan.

### Otteet
Oikean käden iskuista 68 % on yksi ääni, vasemman 61 %. Kahden äänen otteista yleisimmät: oikea
terssi 7 %, oktaavi 5 %, seksti 4 %, kvartti 3 %; vasen **oktaavi 11 %**, terssi 5 %, kvintti 4 %.
Helpoimmalla tasolla oikean käden iskuista 81 % on yksi ääni, ja vasemmalla oktaavi, terssi ja
kvintti ovat lähes yhtä yleisiä (5–6 %).

### Apuviivat
Oikean käden nuoteista 70 % on viivastolla, 20 % sen yläpuolella ja 10 % alapuolella. Vasemman 65 %
viivastolla, 20 % yläpuolella (keski-C:n suunta) ja 15 % alapuolella. Helpoimmalla tasolla oikea
85 % viivastolla; vasemmalla **17 % yläpuolella** eli basson ylärekisteri tulee vastaan heti.

## Oikeat katkelmat

`pdmx_katkelmat.json`: **97 katkelmaa** kolmelta helpoimmalta tasolta, kukin kappaleen 8 (tai 4)
ensimmäistä tahtia molemmilla käsillä. Mukana mm. Beyerin alkeisharjoituksia, Czernyä, Duvernoy'ta,
Bachin ja Hookin menuetteja, Beethovenin sonatiineja, Satieta ja Mozartin K. 331:n teema.
Jokaisessa on nimi, säveltäjä, MuseScore-lähde, tahtilaji, etumerkintä ja tapahtumat muodossa
`[alku neljäsosina, kesto, [sävelet]]`. Käytössä v0.3.0:n Pieces-tilassa.

Rajaukset: yksi tahtilaji ja sävellaji, enintään neljä etumerkkiä, ei kohotahtia, ei trioleja,
enintään kolme ääntä kädessä, ei kahta itsenäistä ääntä samalla viivastolla, ei tahtiviivan yli
sidottuja nuotteja, säveltäjä varmasti vapaa, ja sama kappale vain kerran (sävelkulun perusteella,
jotta eri sävellajiin siirretyt sovitukset tunnistetaan). Sovitusten laatua ei ole tarkistettu
käsin, ja osa on nykyisten harrastajien yksinkertaistuksia vapaista teoksista: käy läpi ennen kuin
ohjelmaa jaetaan muille.

## Mitä tästä seurasi Pimputtimelle (toteutettu v0.3.0:ssa)

1. **Rytmitasot oikeassa järjestyksessä:** neljäsosat ja pitkät, sitten 8-osaparit, sitten tauot ja
   `1/2`-solu (isku alkaa hiljaisuudella), vasta sitten 16-osat ja pisteellinen 8-osa. Viidellä
   solulla pääsee 96 %:iin helpoista kappaleista.
2. **Tahtilajit 3/4 ja 6/8:** yhdessä 28 % kappaleista. 6/8:lle omat solut (`0 1/2 1`, `0 1`, `0`).
3. **Kahden käden tila:** aloitus samasta rytmistä (`0 | 0`), sitten toinen käsi pitää, sitten
   8-osat neljäsosaa vasten. Käsien eri rytmit ovat vaikeuden selvin mittari.
4. **Siirtymätaulut PDMX:stä** GiantMIDIn rinnalle tai tilalle: askelliike vastaa paremmin sitä,
   mitä nuottipaperilla oikeasti lukee.
5. **Oikeat katkelmat** palkintoina ja harjoituksina (97 valmiina).
6. Vasemman käden oktaaviote ja basson yläapuviivat aikaisin.
