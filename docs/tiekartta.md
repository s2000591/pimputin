# Tiekartta

## Versio 1 (luvalla, kehittäjä 17.12.2026)

Ks. [suunnitelma.md](suunnitelma.md), Versio 1.

1. Teoria + taitomalli + generaattori + arvio, testeineen (ilman grafiikkaa)
2. Viivasto ja nuotit pygamella (Bravura), diskantti / basso / molemmat
3. MIDI-syöte + varalla tietokoneen näppäimistö
4. Oma pimputusääni ja metronomi
5. Tilat: Note, Melody, Rhythm; soinnut valinnaisena
6. Tallennus ja heikoimmat asiat -näkymä

## Valmis

- v0.1.0 (17.12.2026): versio 1:n kaikki kohdat, ks. [historia.md](historia.md).
- v0.2.0 (17.12.2026): opittu generaattori, kuviot, otteet, mollit ja soiton analyysi (GiantMIDI-ideat alla), ks. [historia.md](historia.md).
- v0.3.0 (17.12.2026): rytmilohkot ja tauot, 3/4, 2/4 ja 6/8, kädet yhdessä, oikeat katkelmat,
  sävellajin värit, unohtamismalli, vaikeuden säätö, putki, ennätykset, viikkotavoite, yhteenveto,
  avautuvat äänet ja tapahtumaloki (PDMX- ja motivaatioideat alla), ks. [historia.md](historia.md).

## Muutosjono (uudet ideat)

Ideat kirjataan tänne ja toteutetaan luvalla.

### Ideat 17.12.2026: GiantMIDI-aineistosta (Claude, kehittäjän pyynnöstä)

**Toteutettu v0.2.0** (lupa 17.12.2026) lukuun ottamatta: velocityn tasaisuus, MIDI-viiveen kalibrointi, oikeat katkelmat kappaleista.

Tausta ja luvut: [giantmidi.md](giantmidi.md).

- **Opittu generaattori:** melodian ja basson Markov-taulut vaikeustasoittain (`pimputin/data/giantmidi.json`),
  taitomallin painot päälle. Kokeilu `tests/giant_demo.py`.
- **Kuviot asioina:** yleisimmät 4 nuotin kuviot (asteikko, heiluri, käännös, murtosointu) taitomalliin,
  jotta ohjelma oppii, mitkä muodot luetaan hitaasti, ei vain mitkä nuotit.
- **Kahden äänen otteet** (terssi, seksti, oktaavi, kvintti) ja kolmisointujen käännökset sointutilaan.
- **Mollisävellajit** ja keski-C:n alueen apuviivat aikaisemmin.
- **Soiton analyysi:** (1) sekaannusmatriisi: mikä nuotti luetaan miksi (viereinen viiva/väli,
  oktaavi, väärä avain); (2) epäröintikartta: mitä ennen reaktioaika venyy (hyppy, apuviiva,
  etumerkki, avaimen vaihto); (3) virhetyypit: väärä suunta, oikea suunta mutta väärä koko,
  etumerkki unohtui, naapurikosketin (lipsahdus, ei lukuvirhe); (4) tasaisuus ja soinnun hajonta
  pianistien vertailuarvoja vasten; (5) tempon ajautuminen (kiirehtii / laahaa) ja systemaattinen
  etu- tai jälkijättö (MIDI-viive pois kalibroimalla); (6) eteenpäin lukeminen: nuotit piiloon
  soittokohdan takaa tai edestä ja mitataan, montako nuottia eteenpäin silmä ehtii;
  (7) velocityn tasaisuus; (8) väsymys: tarkkuus session kuluessa, ehdota taukoa.
- **Oikeat katkelmat:** helpoimmista vapaista kappaleista (esim. Czerny op. 599) poimitut fraasit
  harjoituksiksi vaatisivat kvantisoinnin; parempi lähde nuoteista koodatut tiedostot (Mutopia).

### Ideat 17.12.2026: PDMX-aineistosta (Claude, kehittäjän pyynnöstä)

**Toteutettu v0.3.0** (lupa 17.12.2026).

Tausta ja luvut: [pdmx.md](pdmx.md). Data: `pimputin/data/pdmx.json`, `pimputin/data/pdmx_katkelmat.json`.

- **Rytmitasot uusiksi oikeiden yleisyyksien mukaan:** tauot ja solu `1/2` (isku alkaa
  hiljaisuudella tai sidoksella) mukaan ennen 16-osia; sitten neljä 16-osaa ja pisteellinen 8-osa + 16-osa.
- **Tahtilajit 3/4 ja 6/8** (28 % kappaleista), 6/8:lle omat rytmisolut. Myöhemmin 2/4 ja 2/2.
- **Kahden käden tila:** molemmat viivastot yhtä aikaa. Eteneminen: sama rytmi, toinen käsi pitää,
  8-osat neljäsosaa vasten, lopulta eri rytmit. Käsiparit omina asioinaan taitomalliin.
- **Siirtymätaulut PDMX:stä** (`mel`, `bas` samassa muodossa kuin GiantMIDI): valinta tai sekoitus.
- **Oikeat katkelmat** (97 kpl, Beyer, Czerny, Bach, Beethoven ...) harjoituksiksi ja palkinnoiksi.
- **Vasemman käden oktaaviote** ja basson yläapuviivat aikaisemmin.

### Ideat 17.12.2026: edistyminen, vaikeuden säätö ja motivaatio (kehittäjän kysymys, Clauden ehdotukset)

**Toteutettu v0.3.0** (lupa 17.12.2026) lukuun ottamatta: taitomallin uudelleenlaskenta lokista
(loki kirjoitetaan jo), session päättäminen onnistumiseen ja yllätysbonusten muut muodot.

Tausta: [motivaatio.md](motivaatio.md).

- **Tapahtumaloki:** jokainen yritys omalle rivilleen, taitomalli lasketaan lokista.
- **Kalenteriaika ja kestävyys** asioille (unohtaminen päivien välillä, Anki-tyyliin).
- **Sessiot ja omat ennätykset** talteen.
- **Vaikeuden säätö kahdella ikkunalla**, jatkuvat nupit (tempo, pituus, ennakko) ennen uusia
  alueita, yksi uusi asia kerrallaan, hiljainen helpotus, session muoto.
- **Palkitsevuus:** oikea musiikki palkintona, välitön palaute ja putki, ennätykset, edistymiskartta,
  lyhyt sessio ja yhteenveto, yllätykset, viikkotavoite.

### Idea 17.12.2026: soinnutustyöpaja ja harmoniatutor (kehittäjä)

Oma ohjelma tai Pimputtimen sisarohjelma, joka keskustelee Clauden kanssa API:n kautta. Ks.
[soinnutustyopaja.md](soinnutustyopaja.md). Ei toteuteta ennen kehittäjän lupaa.

### Idea 17.12.2026: sävellajin värit (kehittäjä)

**Toteutettu v0.3.0.** "Sävellajit, joissa on paljon ylennyksiä tai alennuksia, ovat olleet
hankalia muistaa: olisi kiva, jos ylennettävät ja alennettavat nuotit saisi halutessaan eri värillä."

### Jatkoideoita v0.3.0:n jälkeen (Claude)

- **Taitomallin laskenta lokista:** työkalu, joka rakentaa taitomallin `pimputin-loki.jsonl`:stä,
  jotta algoritmin muutokset voi kokeilla koko historiaa vasten.
- **Katkelmien läpikäynti käsin:** 97 katkelman sovitusten laatu on tarkistamatta; huonot pois,
  ja lisää katkelmia muista vapaista lähteistä (Mutopia).
- **Katkelmat Rhythm-tilassa** (metronomin kanssa) ja koko kappale alusta loppuun ilman taukoa.
- **Sidokset ja kaksi ääntä samalla viivastolla** nuotinnukseen: avaisi noin 20 katkelmaa lisää.
- **Sävellajin värit koskettimistossa:** sävellajin mustat koskettimet samalla värillä.
- **MIDI-viiveen kalibrointi ja velocityn tasaisuus** (jäi v0.2.0:sta).
- **Käsiparit tilastoihin:** mikä oikean ja vasemman käden rytmiyhdistelmä hidastaa eniten.

### Toive 17.12.2026: C++-versio ennemmin kuin myöhemmin (kehittäjä)

"Kokeile ehdottaa ohjelman uudelleentekemistä C++:lla mieluummin ennemmin kuin myöhemmin (kun se
on jo hyvin hankalaa)." Claude ottaa asian puheeksi oma-aloitteisesti. Tilanne v0.3.0:ssa:
logiikka (teoria, taito, generaattori, arvio, kappaleet, edistyminen) on erillään pygamesta ja
testattu, joten se on siirrettävissä; jokainen uusi ominaisuus kasvattaa siirron työtä.
Clauden ehdotus: v0.3.0 testataan ensin oikeilla koskettimilla (mitkä ominaisuudet jäävät
käyttöön), ja siirto C++/Qt:hen päätetään heti sen jälkeen, ennen seuraavaa isoa ominaisuuserää.
Päätös vaikuttaa myös harmoniaytimeen: jos C++ on tulossa pian, ydin kannattaa kirjoittaa suoraan
C++:lla tai ainakin niin, että se on helppo kääntää (ks. [rajapinnat.md](rajapinnat.md)).
