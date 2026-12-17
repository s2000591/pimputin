# Soinnutustyöpaja ja harmoniatutor (pohdintaa 17.12.2026)

Kehittäjän idea 17.12.2026. Ei toteuteta ennen lupaa; avoimet kysymykset lopussa.

## Mitä kehittäjä haluaa

- Oma sovellus, joka osaa keskustella Clauden kanssa.
- Hyvä tutori klassisen neliäänisen harmonian, muun soinnutuksen ja musiikin teorian opetteluun.
- **Erityisesti:** tehdä itse omia melodioita (pimputuksia), soinnuttaa niitä yhdessä eri tavoilla
  ja miettiä, miksi jokin toimii ja jokin ei, ja mihin suuntaan tietty sointuvalinta vie tunnelmaa.

## Tekninen pohja: Claude API

- Claude API + Pythonin `anthropic`-kirjasto. API-avain Claude Consolesta ympäristömuuttujaan
  `ANTHROPIC_API_KEY`, ei koskaan koodiin tai repoon.
- API ei muista mitään kutsujen välillä: ohjelma pitää itse viestilistaa ja lähettää sen joka
  kerta. Muisti, tallennus ja konteksti ovat siis ohjelman päätettävissä.
- Laskutus käytön mukaan, erillään Claude-tilauksesta. Max-, Ultra- ja Team-tilauksiin kuuluu
  kuukausittaisia API-krediittejä, jotka otetaan käyttöön linkittämällä Console-organisaatio
  (tilanne 17.12.2026, tarkista ajantasainen tieto: <https://platform.claude.com/docs/en/get-started>).

## Työnjako: koodi tarkistaa, Claude selittää

Claude selittää teoriaa ja perustelee valintoja hyvin, mutta nuottitason tarkistuksessa se tekee
välillä virheitä (rinnakkaiskvintti jää huomaamatta tai nähdään olematon). Siksi:

- **Koodi** tarkistaa yksiselitteiset asiat: rinnakkaiset ja peitetyt kvintit ja oktaavit, äänten
  risteäminen, äänialat, välit äänten kesken, johtosävelen ja septimin purkaus, kahdennukset;
  soinnutuksessa se, sopiiko sointu melodian säveleen vai onko sävel hajasävel.
- **Claude** saa tehtävän, ratkaisun ja tarkistimen löydöt ja selittää: miksi kohta on ongelma,
  miten sitä voi lähestyä, mitä harjoitella seuraavaksi. Ohje: vihje, ei valmista ratkaisua.

## Soinnutustyöpaja (pääidea)

Tunnelmasta ei voi puhua kuulematta, joten ydin on A/B-kuuntelu.

1. Melodia soitetaan koskettimilla (Pimputin lukee jo MIDIn, piirtää nuotit ja soittaa).
2. Claude ehdottaa 3–4 selvästi erilaista soinnutusta rakenteisena datana (sointu per isku ja
   äänet), jotta ohjelma voi soittaa ne. Esim. pelkät pääsoinnut, välidominantit, mollista lainatut
   soinnut, urkupiste, kromaattiset terssisuhteet.
3. Versiota vaihdetaan napilla. Jokaisen vieressä perustelu: mitä sointu tekee melodian sävelelle
   (pohja, terssi vai jännite) ja mihin se vetää.
4. Kehittäjä muuttaa itse yhden soinnun ja kysyy, mitä tapahtui. Yhden muutoksen vertailu opettaa eniten.
5. Omat havainnot talteen melodian yhteyteen: oma sointusanakirja omin sanoin ja esimerkein.

Rajoitteet harjoituksina: vain kolme sointua, basso laskee asteittain, sama melodia
rinnakkaismollissa, tyyli esiasetuksena (Brahms, pelimusiikki, modaalinen psy).

## Harmoniatutor (neliääninen satsi)

Sama runko: annettu basso tai sopraano ruudulle, neljä ääntä soitetaan tai kirjoitetaan, tulos
kuullaan, tarkistin osoittaa virheet ja Claude selittää. Malliksi Bachin koraalit (vapaita,
saatavilla valmiiksi koodattuina): ohjelma voi näyttää, miten Bach ratkaisi saman kohdan.
Tehtävätyypit: numeroitu basso, sopraanon soinnutus, modulaatiot, myöhäisromanttinen kromatiikka.

## Kokeilu ilman omaa ohjelmaa

Melodia kirjoitetaan chattiin nuottiniminä ja kestoina, ja Claude tekee siitä soitettavan
vertailun (sama melodia muutamalla soinnutuksella, perustelut vieressä). Siitä näkee, mitä oman
ohjelman pitäisi osata.

## Avoimet kysymykset

- Seuraako kehittäjä jotain oppikirjaa tai kurssia? Tutor kannattaa rakentaa sen järjestyksen ympärille.
- Tehtävät koskettimilla vai kirjoittamalla?
- Oma ohjelma vai Pimputtimen uusi tila?
