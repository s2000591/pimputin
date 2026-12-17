# GiantMIDI-Piano: mitä aineistosta saatiin irti (17.12.2026)

Kehittäjä toi aineiston `midis_v1_2.zip` (ByteDance, **CC BY 4.0**, lähde mainittava). Työkalut:
[tyokalut/giantmidi/](../tyokalut/giantmidi/) (C-lukija + Python-analyysi; itse MIDI-tiedostoja ei ole repossa).
Tulostaulukot ohjelman käyttöön: `pimputin/data/giantmidi.json`.

## Mitä paketissa on

- 10 855 tiedostoa, 2 786 säveltäjää, **38,7 milj. nuottia, noin 1 220 tuntia**. Mediaanikappale 4 min, 2 100 nuottia.
- Eniten: Liszt (30 h), Schubert, Beethoven, J. S. Bach, Scarlatti, Czerny (16 h), Chopin. Noin 300
  opetuskokoelmaa (Czerny op. 599, Köhler, Berens, Bertini, Beyer, Aaron Piano Course, Mikrokosmos).
- Tiedostot on **litteroitu koneellisesti äänitteistä**: nuotit sekunteina (kiinteä 120 BPM, ei
  oikeita tahteja), yksi raita (ei käsiä), ei sävellajia. Mukana velocityt ja pedaali.
- Mukana on myös urku-, kitara- ja luuttukappaleita sekä nykysäveltäjiä: aineisto ei ole puhdas.

## Miten analysoitiin

Sävellaji arvioitiin kappaleittain (Krumhansl), samanaikaiset nuotit ryhmiteltiin (30 ms), kädet
erotettiin liukuvalla korkeusrajalla, "melodia" = oikean käden ylin ääni ja "basso" = vasemman alin.
Liike muutettiin sävellajin asteiksi. Kappaleet jaettiin viiteen vaikeustasoon (nuottitiheys,
moniäänisyys, kromatiikka, ääniala, käden ote, hyppyjen osuus, nopeiden nuottien osuus).

**Varaukset:** ylin ääni ei ole aina melodia (murtosoinnut, säestys), sävellaji on yksi per kappale
(modulaatiot näkyvät kromatiikkana), litterointivirheet, ja rytmi on esittäjän vapaata ajoitusta.

## Tulokset

### Melodian liike (asteina)
Toisto 14 %, sekunti 36 % (alas 20, ylös 17), terssi 17 %, kvartti 11 %, kvintti 7 %, oktaavi 5 %.
- Helpoin viidennes: sekunti 47 %, kvartti tai suurempi 25 %. Vaikein: sekunti 31 %, kvartti+ 37 %.
- **Hypyn jälkeen suunta vaihtuu:** sekunnin jälkeen 40–49 %, terssin 53 %, kvartin 60 %,
  kvintin 68 %, oktaavin 74 %. Yleisin jatko hypylle on sama hyppy takaisin.
- Alaspäin askel jatkuu askeleena todennäköisemmin kuin ylöspäin (35 % vs 30 %).
- Yleisimmät neljän nuotin kuviot: asteikko alas, toisto, heiluri (-1+1-1), asteikko ylös, heiluri
  ylös, käännökset. **30 yleisintä kuviota kattaa 28 %, 300 kuviota 62 %** kaikesta.

### Bassolinja
Toisto 19 %, sekunti 21 %, terssi 15 %, kvartti 12 %, kvintti 13 %, oktaavi 9 %. Basso liikkuu aivan
eri tavalla kuin melodia: kvartin alas jälkeen 38 % palaa kvartin ylös, oktaavin alas jälkeen 39 %
oktaavin ylös (heiluribasso), ja kuviot [+4-4+4], [+7-7+7], [+2-2+2] ovat kärjessä.

### Rytmi (peräkkäisten nuottivälien suhde)
Sama aika-arvo 44 %, kaksinkertainen tai puolet 16 %, 3:2 / 2:3 yhteensä 20 % (osin rubatoa, osin
trioleja ja pisteellisiä), kolminkertainen 8 %, nelinkertainen 5 %.

### Otteet ja soinnut
- Yhden käden otteista noin 70 % on **kaksi ääntä**: oktaavi (oikea 28 %, vasen 39 %), terssit,
  kvartti, sekstit, kvintti. Kolme ääntä 22 %, neljä 6 %.
- Kolmisoinnut: perusmuoto, 1. ja 2. käännös lähes yhtä yleisiä (duuri 22 / 18 / 19 %).
- Duurissa asteittain: I 22 %, IV 12 %, V 8 % (lisäksi dominanttiseptimit), vi 6 %, ii 5 %.
- Vasemmassa kädessä kvintti+oktaavi ja dom7 ilman kvinttiä ovat yleisiä.

### Sävellajit ja ääniala
C, G, D, F, Eb, A, a-molli, Ab, Bb, E. Helpoimmassa viidenneksessä C, G, a-molli, F, g-molli,
e-molli, D, d-molli. Nuoteista 37 % on diskanttiviivastolla, 24 % bassoviivastolla ja **16 %
viivastojen välissä (A#3–D#4)**, eli keski-C:n ympäristön apuviivat ovat todella yleisiä.

### Vertailuarvot oikeilta pianisteilta
- **Tasaisuus juoksutuksissa** (nuottivälien vaihtelukerroin, 213 000 kahdeksan nuotin ikkunaa):
  mediaani 9 %, paras neljännes alle 6 %, heikoin kymmenys yli 14 %.
- **Soinnun äänten samanaikaisuus:** mediaani 15 ms, 95 % alle 40 ms, 99 % alle 55 ms.
- Velocityn hajonta juoksutuksissa: mediaani 7 (asteikolla 0–127).
- Artikulaatio (kesto / nuottiväli): mediaani 1,0; 42 % nuoteista soi seuraavan päälle (legato).

## Mitä tästä seuraa Pimputtimelle (ehdotuksia, ks. tiekartan muutosjono)

1. Generaattori oppimaan: Markov-taulut tasoittain, erikseen melodialle ja bassolle
   (`giantmidi.json`, kuva `docs/kuvat/giant-demo.png`; vertailuskripti poistettiin v0.3.0:ssa).
2. Bassoavaimelle oma liike (kvartit, kvintit, oktaavit), ei sama kuin diskantille.
3. Kuviokirjasto: yleisimmät 4 nuotin kuviot omina "asioinaan" taitomallissa.
4. Kahden äänen otteet (terssit, sekstit, oktaavit) ennen kolmisointuja; käännökset mukaan heti.
5. Sävellajijärjestykseen mollit (a, e, d) duurien rinnalle; keski-C:n alue aikaisin molemmilla avaimilla.
6. Sointuikkuna 150 ms on antelias (pianisteilla 99 % < 55 ms): hajonta voidaan näyttää palautteena.
7. Tasaisuuspalaute rytmitilaan vertailuarvoja vasten.
