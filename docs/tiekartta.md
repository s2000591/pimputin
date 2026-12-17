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
