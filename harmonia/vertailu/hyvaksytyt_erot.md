# Music21-vertailun erot ja rajaukset

## Periaate

Music21 on riippumaton vertailukohta, ei automaattinen oikea vastaus.
Erota matemaattiset virheet, vaihtoehtoiset tulkinnat, nimikäytännöt ja
puuttuva tuki. Älä peitä uusia eroja lisäämällä yleisiä poikkeussääntöjä.
Uuden ajon tulokset tarkastetaan ennen 0.1.0-version hyväksymistä.

## Aiemmassa ristiinluvussa dokumentoidut käytännöt

- Laskeva kromaattinen priimi: Harmonia käyttää priimissä soivan
  etäisyyden itseisarvoa, joten laatu on ylinouseva molempiin suuntiin.
  Claude raportoi PR #6:n katselmoinnissa music21:n käyttävän laskevissa
  tapauksissa vähennettyä nimitystä. Sopimuksen mukainen oma käytäntö
  säilytetään; ei yleistä kaikkien intervallierojen hyväksyntää.
- Äärimmäiset kirjoitusasut (esim. B##3–Fbb4) arvioidaan kirjoitetun
  intervallin ja soivan etäisyyden perusteella. Claude raportoi PR #6:ssa
  poikkeamia music21:n nimissä. Yksittäiset tapaukset tarkistetaan
  uudessa ajossa; ei automaattista hyväksyntää.
- Sävellajit: Clauden PR #7–12 -ristiinluvun mukaan 135 tuettua
  sävellajia vastasivat music21:tä, 180 hylättyä ylitti seitsemän
  etumerkin rajan. Tämä on Clauden raportoima aiempi tulos, ei tämän
  skriptin uusi testiajo.

## Sointuvertailun tulkinta

Täsmälliset mallit kattavat 30 sovittua rakennetta. Music21 voi antaa
toisen nimen, ehdottaa eri perussäveltä tai nimetä myös malliston
ulkopuolisia rakenteita. Enharmonista kirjoitusasua ei pakoteta.
Ensimmäisen ehdokkaan ero ei ole sama asia kuin vertailutulkinnan
puuttuminen kaikista ehdokkaista. Vajaat osumat ovat erillinen
valinnainen tunnistusmuoto ja niiden regressiot ovat C++-testeissä.

Basson MIDI ja intervallivektori eivät riipu nimityksestä. Niiden
ristiriidat ovat tutkittavia virheitä, eivät hyväksyttyjä eroja.
Tasakorkuisen basson kirjoitusasu voi erota.

Sävellajin **arviointi** kokonaisesta teoksesta ja rinnakkaisliikkeiden
tarkistus eivät ole vielä toteutettuja; niitä ei väitetä vertailutestatuiksi.
Ei myöskään prime form- tai Forte-luokitusta.

## Uuden vertailun tila

18.12.2026: vertailuskripti laadittu, music21:n dokumentaatio tarkistettu.
Tässä ympäristössä music21 ei ole asennettuna eikä suora GitHub-yhteys
toimi, joten koraaliajoa tai sen tuloksia ei ole vielä vahvistettu.
Tämä tiedosto ei ole läpäisyraportti. Uusi erittely tarkistetaan
Clauden ristiinluvussa. Ei korpusaineistoa tai sen nuottiraportteja repoon.

Lähteet:
- https://music21.org/music21docs/moduleReference/moduleCorpusChorales.html
- https://music21.org/music21docs/usersGuide/usersGuide_09_chordify.html
- https://music21.org/music21docs/moduleReference/moduleChord.html
- https://music21.org/music21docs/moduleReference/moduleInterval.html
- https://music21.org/music21docs/about/about.html
