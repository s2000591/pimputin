# Versiohistoria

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
