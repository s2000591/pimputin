# Versiohistoria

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
