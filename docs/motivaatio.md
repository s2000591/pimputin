# Edistyminen, vaikeuden säätö ja motivaatio (pohdintaa 17.12.2026)

Kehittäjän kysymys 17.12.2026: miten edistyminen pitäisi tallentaa ja vaikeustaso säätää, jotta
harjoittelu on aina sopivan haastavaa mutta ei turhauttavaa, ja miten aivot saavat kaipaamansa
dopamiinin, jotta mielenkiinto pysyy yllä? Alla Clauden ehdotukset nykyistä `taito.py`:tä vasten.
**Suurin osa toteutettiin v0.3.0:ssa** (ks. [historia.md](historia.md)); toteuttamatta jääneet
kohdat on merkitty alla.

## Lähtötilanne (v0.2.0)

- Jokaiselle asialle liukuva tarkkuus ja reaktioaika (`Asia`), tasot alueille, sävellajeille ja rytmeille.
- 30 viimeisen tehtävän onnistumisprosentti säätää uusien asioiden painoa kohti 80 %:a.
- `viimeksi` on kierrosnumero, ei kellonaika.

## Tallennus

1. **Raaka tapahtumaloki.** Jokainen yritys omalle rivilleen (aika, asia, oikein/väärin,
   reaktioaika, tila) tiedostoon, johon vain lisätään. Taitomalli lasketaan lokista. Kun algoritmi
   muuttuu, koko historia voidaan laskea uudestaan eikä mitään menetetä. *(v0.3.0: loki
   kirjoitetaan; uudelleenlaskenta lokista on vielä tekemättä.)*
2. **Kalenteriaika ja kestävyys.** Asialle aikaleima ja arvio siitä, kuinka monta päivää se pysyy
   mielessä. Onnistuminen pitkän tauon jälkeen kasvattaa kestävyyttä paljon, heti perään toistettu
   vähän (Ankin idea). Nyt ohjelma ei erota minuutin ja kahden viikon taukoa.
3. **Sessiot ja ennätykset.** Sessiosta päivä, kesto, tarkkuus ja mediaaniaika tiloittain;
   asiakohtaisesti paras aika. Kaikki palkitseva palaute rakentuu näistä.

## Vaikeuden säätö

Tavoite noin 80–85 % onnistumista on oikea: oppimistutkimuksessa tehokkain alue on noin 85 %.

- **Kaksi ikkunaa.** Pitkä (30) ohjaa sisältöä kuten nyt. Lyhyt (noin 6) reagoi heti: kolmen virheen
  jälkeen varma onnistuminen hallitusta aineistosta, pitkän putken jälkeen jotain uutta.
- **Jatkuvat nupit ennen sisältöä.** Tempo, fraasin pituus ja ennakko säätyvät portaattomasti.
  Uusi alue avataan vasta, kun nämä ovat jo ylhäällä.
- **Yksi uusi asia kerrallaan.** Uusi sävellaji tutulla rytmillä ja äänialalla, uusi rytmi tutuilla
  nuoteilla. Nyt `musiikkitaso` nostaa kaikkea yhtä aikaa.
- **Helpotus tehdään hiljaa.** Tasoja ei pudoteta näkyvästi.
- **Session muoto.** Lämmittely hallitulla, keskelle vaikein, loppuun onnistuminen.
  *(v0.3.0: lämmittely ja viiden minuutin yhteenveto; loppua ohjelma ei vielä osaa ennakoida.)*

## Palkitsevuus

Tylsyys on yhtä paha kuin turhautuminen. Tärkeysjärjestyksessä:

1. **Oikea musiikki palkintona.** Kun taidot riittävät, avautuu oikea katkelma
   (`pdmx_katkelmat.json`): "osaat nyt lukea tämän menuetin alun".
2. **Välitön palaute jokaisesta nuotista:** pieni ääni ja välähdys, putkessa nouseva sävel.
   Virheestä neutraali ääni, ei rangaistusta.
3. **Omat ennätykset:** "nopein G2 tähän mennessä", "apuviivat 2,1 s → 1,3 s kahdessa viikossa".
4. **Näkyvä kartta:** koskettimisto tai viivasto täyttyy hallituksi, laskuri "hallussa 43/120".
5. **Lyhyt sessio, jolla on loppu:** viisi minuuttia ja yksi konkreettinen parannus yhteenvedossa.
6. **Yllätykset:** satunnainen bonuskierros tai uusi pimputusääni. Ennalta arvaamaton palkinto
   pitää kiinnostuksen paremmin kuin säännöllinen.
7. **Viikkotavoite** ("4 päivänä viikossa") katkeamattoman päiväputken sijaan.

Vältettävät: laskevat numerot, menetetty edistys ja kaikki, mikä tuntuu arvostelulta.
