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

## Lisäideat kehittäjän ChatGPT-keskustelusta (17.12.2026)

Kehittäjä kävi aiheesta keskustelun ChatGPT:n kanssa ja toi sen tänne. Uutta edelliseen nähden:

- **Tutor käyttää paikallista moottoria työkaluna** (API:n työkalukutsut): malli kutsuu itse
  ohjelman analyysifunktioita ja tarkistaa ehdotuksensa ennen kuin näyttää ne. Korjaa mallin
  heikkouden nuottitason tarkkuudessa paremmin kuin pelkkä jälkitarkistus.
- **Sokkovertailu:** vaihtoehdot kuunnellaan ennen kuin näkee, mitä ne ovat, ja vaikutelma
  kuvaillaan omin sanoin. Teoria vasta sitten.
- **Haarautuvat versiot:** jokaisella soinnutuksella oma keskustelu ja omat muistiinpanot, joihin
  voi palata kuukausien päästä.
- **Kysymys suoraan valitusta kohdasta:** valitaan kaksi tahtia tai yksi sointu ja kysytään siitä
  ("miten tästä saisi nostalgisemman?", "miksi bassolinja tuntuu tässä kömpelöltä?").
- **Viisi tarkastelutasoa** tutorin selityksille: vertikaalinen (samanaikaiset intervallit),
  horisontaalinen (äänten liike), funktionaalinen (odotukset), tonaalinen (sävellajin tuntu),
  rakenteellinen (jännitteen kaari fraasissa).
- **Työskentelytilat:** tutkiva soinnutus, klassinen neliäänisyys, tunnelmatutkimus (yksi sointu
  kerrallaan), tyylitutkimus, sokkovertailu, vihjetila.
- **Henkilökohtainen harmoninen sanakirja**, josta tutor oppii kehittäjän oman sanaston; myöhemmin
  haku tunnelmasanoilla.
- **Kustannusmittari ja kuukausibudjetti**, mallin valinta käyttöliittymästä, pitkän keskustelun
  tiivistäminen.
- **Periaate tutorin ohjeisiin:** sointu ei tarkoita aina samaa tunnetta; vaikutelma riippuu
  ympäristöstä, äänenkuljetuksesta, rekisteristä ja odotuksista, ja kehittäjä päättää itse, mitä
  se hänelle edustaa.
- Käyttökohteena myös Dungeonin musiikki.

Varaus: keskustelun hintataulukkoa ja mallinimiä ei ole vahvistettu. Laskutapa (tokenit sisään ja
ulos per vuoro) on oikea, mutta hinnat pitää katsoa käytettävän palvelun hinnastosta.

## Editori ja kirjastot (kehittäjä 17.12.2026)

- **Editori trackerina ja piano rollina**, ei nuottieditorina (kehittäjän päätös). Molemmat ovat
  ruudukoita, tuttuja ja yksinkertaisia toteuttaa. Sointurivi omana sarakkeenaan, ja eri
  soinnutusversiot rinnakkaisina sarakkeina.
- **Nuottikuva vain katseltavana näkymänä** samasta datasta. Valmiit kirjastot:
  - **Verovio** (C++, Python-sidokset): piirtää MusicXML:stä tai MEI:stä nuottikuvan SVG:nä.
    Sopii sekä Python-kokeiluun että Qt-versioon.
  - **music21** (Python): analyysi eli iso osa paikallisesta moottorista valmiina (sointujen
    tunnistus, sävellajianalyysi, roomalaiset numerot, intervallit, äänenkuljetus) ja Bachin
    koraalit mukana. Ei piirrä nuotteja itse.
  - LilyPond (erillinen ohjelma, kaunein jälki, kankea reaaliaikaan), VexFlow ja abcjs
    (JavaScript, vain selainkäyttöliittymään).
- Lisenssit tarkistettava ennen jakelua (muistinvaraisesti Verovio LGPL, music21 BSD).

## Työnjako: Claude ja GPT (kehittäjän ehdotus 17.12.2026)

Kehittäjä ehdotti projektin tekemistä Clauden ja GPT:n yhteistyönä. GPT:n ehdotus (luettuaan
version 0.2.0): Claude jatkaa adaptiivista nuotinlukumoottoria, GPT ottaa harmonialaboratorion
musiikkiteoreettisen ytimen omana, käyttöliittymästä riippumattomana kokonaisuutenaan. GPT:n
huomiot ytimen vaatimuksista: enharmonisten sävelten erottaminen (Gis ja As), itsenäiset
sopraano-, altto-, tenori- ja bassoäänet, harmoninen ja melodinen molli sekä muut asteikot,
monitulkintaiset soinnut vaihtoehtoisine analyyseineen, äänenkuljetus ja harmoninen konteksti.
Pelkkä MIDI-numero ei riitä näihin.

Clauden kanta: työnjako on järkevä. Ehdotukset pelisäännöiksi (kehittäjä päättää):

1. **Oma kansio tai oma repo** harmoniaytimelle (esim. `harmonia/`) omine testeineen. Kumpikaan
   ei muokkaa toisen moduuleja ilman merkintää tiekartassa.
2. **Oma pieni ydin, music21 tarkistimena** (tarkennettu kehittäjän kysymyksen jälkeen: sointujen
   tunnistus ei ole laskennallisesti raskasta; music21:n hinta on kirjaston koko ja oma laaja
   oliomallinsa, eikä sitä voi siirtää C++:aan). Oman ytimen tuloksia verrataan testeissä
   music21:n tuloksiin Bachin koraaleilla; music21 ei ole ajonaikainen riippuvuus.
3. **Yhteinen sävelluokka** (kirjain, muunnos, oktaavi). Pimputtimessa on v0.3.0:sta
   `teoria.nimesta()` ja `Paikka` kirjoitusasun säilyttämiseen; Pimputin voi myöhemmin siirtyä
   käyttämään yhteistä luokkaa.
4. **Testit ratkaisevat:** kaikki testit läpi ennen yhdistämistä (`.github/workflows/testit.yml`
   ajaa ne jokaisella työnnöllä).
5. **Repo on ainoa yhteinen muisti:** tiekartta, historia ja ohjetiedosto. Yhteinen `AGENTS.md`,
   johon `CLAUDE.md` viittaa. Kehittäjä yhdistää ja ratkaisee ristiriidat.

Luonnokset: [AGENTS.md](../AGENTS.md) (toimintatavat), [rajapinnat.md](rajapinnat.md)
(tietorakenteet ja ytimen funktiot) ja [viestit.md](viestit.md) (viestit agenttien välillä).
GPT ei ole saanut lupaa aloittaa; rajapinnat sovitaan ensin (kehittäjä 17.12.2026).

**Kehittäjän päätökset 17.12.2026:** harmoniaydin suoraan C++:lla, samaan repoon (`harmonia/`),
oman alueen muutokset saa yhdistää itse vihreillä testeillä, ja ensimmäinen osa on sävel,
intervalli, sointu, soinnun tunnistus ja melodiaan sopivien sointujen haku.

## Veto ja pitkät linjat (keskustelu 1.1.2027)

**Ei toteutuslupaa.** Kehittäjä piti kahta näkymää mahdollisena ideana harmonian opetteluun, mutta
ei sävellysohjelmaan: "sävellysoftaan se olisi liikaa apuja". Loimeen näitä ei siis tehdä.

Lähtökohta oli kysymys, millainen näkymä kertoisi musiikista enemmän kuin piano roll ja tracker.
Sävelkello (12 säveltä ympyrässä) hylättiin: se näyttää vain sen, minkä sointujen
puoliaskelnumerot (duuri `047`, molli `037`) kertovat kehittäjälle muutenkin. Jäljelle jäi kaksi
asiaa, jotka eivät näy numeroista:

- **Veto:** jokaisen soinnun kohdalla pieni merkki siitä, lepääkö sointu, liikkuuko se vai
  vaatiiko se jatkoa. Sama sointu voi olla koti yhdessä kappaleessa ja kynnys toisessa.
- **Pitkät linjat:** basso ja ylin ääni koko pätkän mitalta kahtena viivana. Niistä näkee,
  kulkevatko äänet jonnekin vai pyörivätkö ne paikallaan.

Clauden tarkennukset (kehittäjä voi poistaa):

- Merkit näytetään vasta, kun oma ratkaisu on tehty. Ensin ohjelma kysyy: "Mihin tämä sointu
  sinusta haluaa?" Tarkoitus on harjoittaa korvaa, ja lopulta merkkejä ei tarvita.
- Veto riippuu tyylistä, joten ohjelma sanoo "yllättävää" eikä "väärin". Koetapaus on kehittäjän
  ensimmäinen Loimella tekemä kuvio, jossa Em vaihtuu Cm:ksi: G pysyy (0), B nousee C:hen (1) ja
  E laskee Eb:hen (1). Klassisen satsin säännöillä arvio voisi olla moite, vaikka siirto on tarkoituksellinen.
- Avoin: kuka arvioi vedon? Harmoniaydin voisi laskea sen sävellajista ja tyylistä, tai tutor voisi
  sanallistaa sen. Jos ydin laskee sen, asia sovitaan ensin GPT:n kanssa.

## Avoimet kysymykset

- Seuraako kehittäjä jotain oppikirjaa tai kurssia? Tutor kannattaa rakentaa sen järjestyksen ympärille.
- Tehtävät koskettimilla vai kirjoittamalla?
- Oma ohjelma vai Pimputtimen uusi tila?
