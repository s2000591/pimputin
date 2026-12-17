# Pimputin: suunnitelma

Adaptiivinen nuotinlukuharjoitusohjelma pianolle. Nuotit näkyvät ruudulla, vastataan soittamalla
MIDI-koskettimilla, ja ohjelma oppii, mitkä asiat sujuvat ja mitkä eivät, ja painottaa harjoituksia
niihin. Jatkaa [s2000591/sightread](https://github.com/s2000591/sightread)-repon suunnitelmaa
(kehittäjä 17.12.2026: "korvaa sightreadin").

## Lähtökohdat (kehittäjä 17.12.2026)

- **Oma käyttö ensin.** Kaupallinen julkaisu ehkä myöhemmin, ei tavoitteena nyt.
- **Python, proof of concept, "ihan huvin vuoksi".** Jos projekti muuttuu vakavammaksi ja Python ei
  riitä, tehdään uudestaan C++:lla (Qt, kuten Lipasto, Ullakko ja Puuha). Siksi logiikka pidetään
  erillään piirtämisestä, jotta sen voi siirtää.
- **AI kirjoittaa koodin;** Python valittu, jotta koodia on helppo lukea ja siitä voi oppia.
- **Koodia saa kirjoittaa:** kotistudio valmistuu viikonloppuna 19.–20.12.2026 (kehittäjä
  17.12.2026), joten sightreadin "ei koodia ennen studiota" -sääntö on täytetty.
- **Käyttöliittymä englanniksi**, dokumentit ja kommentit suomeksi.

## Versio 1

Kaikki alla oleva kuuluu ensimmäiseen versioon (kehittäjä 17.12.2026: "nuo kaikki ei ole
mielestäni liikaa heti ekassa versiossa").

### Tilat
1. **Note:** yksi nuotti (tai valinnaisesti sointu) ruudulla. Soitetaan, ohjelma kertoo heti
   oikein/väärin ja oikean vastauksen. Mitataan myös reaktioaika.
2. **Melody:** lyhyt generoitu fraasi (2–4 tahtia). Odotustila: kohdistin etenee, kun nuotti on
   oikein. Pakottaa lukemaan rivinä eikä yksittäisinä nuotteina.
3. **Rhythm:** melodia metronomin tahdissa. Jokainen nuotti pisteytetään sävelkorkeuden ja
   ajoituksen mukaan (etuajassa / ajallaan / myöhässä, raja millisekunteina, säädettävä).

### Nuottiavaimet
- **Diskantti, basso tai molemmat (pianon kaksoisviivasto)** heti alusta. Kumpi tahansa tai
  molemmat voidaan kytkeä päälle (kehittäjä 17.12.2026).

### Soinnut (valinnainen)
- Alkeelliset soinnut valinnaisena: kolmisoinnut perusmuodossa, myöhemmin käännökset. Oikein, kun
  kaikki soinnun sävelet ovat painettuina samaan aikaan (pieni aikaikkuna, esim. 150 ms).

### Ääni
- **Ohjelmasta kuuluu oma alkeellinen pimputusääni** (kehittäjä 17.12.2026), jotta harjoittelu
  onnistuu ilman DAW:ia tai syntikkaa. Toteutus: pygamen mikserillä syntetisoitu yksinkertainen
  aaltomuoto (esim. pehmeä kolmio tai sini, lyhyt verhokäyrä), ei ulkoisia äänitiedostoja.
  Voi kytkeä pois, kun koskettimisto soittaa omaa syntikkaa.
- Metronomin naksutus samalla tavalla.

### Taitomalli ("ohjelma oppii, miten hyvin soitan")
- Jokaisesta **asiasta** pidetään kirjaa erikseen: nuotti avaimittain (esim. G4 diskantissa),
  myöhemmin intervalli, rytmisolu, sävellaji ja sointu.
- Jokaiselle asialle liukuva arvio osumatarkkuudesta ja reaktioajasta (eksponentiaalinen
  liukuva keskiarvo: uusimmat yritykset painavat eniten, vanhat virheet eivät kummittele ikuisesti).
- **Painotettu arvonta:** heikot asiat tulevat useammin (`random.choices` + painot); oikein mutta
  hitaasti tunnistettu ei ole vielä opittu.
- **Vaikeuden säätö:** harjoitukset valitaan niin, että onnistuminen pysyy noin 80 %:ssa.
- **Alueiden avaaminen:** kun alue on hallussa, mukaan tulee uutta, esim.
  1. viivaston nuotit, 2. apuviivat, 3. toinen avain, 4. etumerkit ja sävellajit, 5. soinnut.
- Spaced repetition -ajatus (vrt. Anki): opitut asiat tulevat harvemmin, mutta eivät katoa.

### Generaattori (versio 1: sääntöpohjainen)
- Enimmäkseen askelliikettä, hyppyjä harvemmin; hypyn jälkeen yleensä palataan askelin.
- Rajattu ääniala taitomallin mukaan, fraasi päättyy perussäveleen.
- Rytmisolut yksinkertaisimmista alkaen (kokonuotti, puolinuotti, neljäsosat, myöhemmin
  kahdeksasosat ja pisteelliset).

### Syöte
- MIDI-koskettimisto (`mido` + `python-rtmidi`), laitteen valinta asetuksista.
- Varalla tietokoneen näppäimistö (testaukseen ja silloin, kun koskettimia ei ole kytketty).

### Nuotinnus
- Oma piirto pygamella + SMuFL-fontti **Bravura** (SIL Open Font License): avaimet, nuotinpäät,
  etumerkit fontin merkkeinä. Verovio harkitaan myöhemmin, jos pidempien melodioiden taitto käy
  työlääksi.

### Tallennus ja tilastot
- Edistyminen JSON-tiedostoon käyttäjän sovelluskansioon, versionumero mukana.
- Näkymä, josta näkee heikoimmat asiat (esim. nuotit värikoodattuna koskettimiston kuvassa).

## Rakenne (alustava)

Logiikka erillään pygamesta, jotta sen voi testata ja myöhemmin siirtää C++:aan.

- `pimputin/teoria.py`: sävelet, avaimet, intervallit, soinnut (MIDI-numeroina).
- `pimputin/taito.py`: taitomalli, painotettu arvonta, unohtaminen ja vaikeuden säätö.
- `pimputin/generaattori.py`: harjoitusten generointi (rytmilohkot, tahtilajit, kädet yhdessä).
- `pimputin/kappaleet.py`: oikeat katkelmat (v0.3.0).
- `pimputin/edistyminen.py`: päiväkirja, viikkotavoite ja kerran yhteenveto (v0.3.0).
- `pimputin/arvio.py`: soiton vertaaminen harjoitukseen (sävel, ajoitus, soinnun aikaikkuna).
- `pimputin/syote.py`, `pimputin/aani.py`: syöte ja ääni.
- `pimputin/tallennus.py`: edistymisen tallennus ja tapahtumaloki.
- `pimputin/nakyma/`: pygame-piirto (viivasto, nuotit, palaute).
- `tests/`: logiikan testit (pytest).

Versiosta 0.3.0 alkaen tilat, tasot ja säädöt on kuvattu tarkimmin [historia.md](historia.md):ssä;
tämä dokumentti kuvaa alkuperäisen version 1.

## Myöhemmin

- **Versio 2: musiikillisempi generaattori** klassisten MIDI-tiedostojen tilastoista (intervallit,
  rytmisolut, kuviot, kädet; Markov-malli tai vastaava). Vain vapaasti lisensoituja tai itse
  tarkistettuja tiedostoja (esim. Mutopia), ei ei-kaupallisia aineistoja.
- **Omat MIDI-tiedostot** harjoituksiksi.
- **Lukeminen muotoina:** intervallitila, soinnun muoto, juokseva rivi (sightreadin ideat).
- **Harmoniaharjoitukset:** bassoääni + sointumerkki → neliääninen sointu, äänenkuljetuksen
  tarkistus, välidominantit ja lainasoinnut.
- **C++/Qt-versio**, jos proof of concept osoittautuu hyväksi.

## Muiden ohjelmien havaintoja (17.12.2026)

- Sight Reading Factory generoi loputtomasti musiikillisia harjoituksia, mutta ei arvioi soittoa
  MIDI:n kautta eikä mukaudu virheisiin; vuositilaus.
- Piano Marvel ja SightReader pisteyttävät myös rytmin; tilaus.
- Harva kertoo painottavansa juuri niitä nuotteja, joissa käyttäjä erehtyy. Se on Pimputtimen ydin.
