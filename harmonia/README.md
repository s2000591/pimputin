# Harmonia 0.0.12 – JSON-sovitin

Itsenäinen C++20-harmoniaydin. Ei verkkoa ajon aikana, ei Qt:ta.
JSON-sovitin käyttää nlohmann/json 3.11.3:a (MIT); CMake lataa
julkaisun tarkistetulla SHA-256:lla. Ensimmäinen käännös tarvitsee
verkkoyhteyden tai paikallisen FetchContent-välimuistin. Pelkkä ydin:
`-DHARMONIA_JSON=OFF`. Lisenssi: https://github.com/nlohmann/json/blob/v3.11.3/LICENSE.MIT

## Käännös

```sh
cmake -S harmonia -B build/harmonia
cmake --build build/harmonia --config Release
ctest --test-dir build/harmonia -C Release --output-on-failure
```

MSVC:n oletusgeneraattorilla työkalu on build/harmonia/Release/harmonia-cli.exe,
Linuxin yksikonfiguraatiogeneraattorilla build/harmonia/harmonia-cli.

## Skeema 1 (ehdotus, hyväksyttävä PR:ssä)

Yksi komento, yksi UTF-8 JSON-pyyntö stdinistä, yksi JSON-rivi stdoutiin.
Esim. `harmonia-cli tunnista_sointu < pyynto.json`.

```json
{"schema":1,"savelet":["C4","E4","G4","A4"]}
```

Onnistunut vastaus: {"schema":1,"ok":true,"tulos":...}. Virhe:
{"schema":1,"ok":false,"virhe":{"koodi":"...","viesti":"..."}}.
Paluukoodi 0 onnistui, 1 pyyntövirhe, 2 väärä argumenttimäärä.
Tyhjä tuloslista on onnistunut vastaus. Ei diagnostisia rivejä stdoutiin.
Pyyntö enintään 1 MiB, enintään 256 säveltä/nuottia/lista,
sisäkkäisyysraja 64. Tuntemattomat kentät ja toistuvat avaimet hylätään.

| Komento | Kentät schema-kentän lisäksi |
|---|---|
| tunnista_sointu | savelet (lista kirjoitettuja säveliä), valinnainen asetukset |
| analysoi_saveljoukko | savelet, valinnainen asetukset |
| sopivat_soinnut | melodia, alku, kesto; valinnaiset savellaji, tyyli, rajoitteet |
| intervalli | alku, loppu (sävelnimi) |
| transponoi | savel, askelero, puolisavelet |
| sointu | sointu (perus, malli, valinnainen basso) |
| sanasto | ei muita kenttiä |

Esimerkki sointuehdotuksista:
```json
{"schema":1,"melodia":[{"savel":"E4","alku":"0","kesto":"1","aani":"mel"}],
 "savellaji":{"perus":"C","asteikko":"duuri"},"alku":"0","kesto":"1",
 "tyyli":{"sallitut_mallit":["duuri","m","maj7"]},
 "rajoitteet":{"vain_diatoniset":true}}
```
Murtoluku on kanoninen merkkijono ("1/3", "0", "2"). Sävellaji voi olla
null. Sointumallin tunniste on sanaston pääte, duurille "duuri"; käytä
sanasto-komentoa tunnisteiden hakemiseen. Sointu palautetaan myös laatu-,
lisat-, merkki-, savelluokat- ja kaannos-kentillä. Johdettujen kenttien
ristiriita hylätään. Merkkiä ei jäsennetä.

Tunnistusasetukset: `{"salli_vajaat":true,"ryhmittele_enharmoniset":true}`.
Molemmat oletuksena false. Vajaa osuma vaatii vähintään kolme soivaa
sävelluokkaa, kaikki pakolliset mallisävelet, ei ylimääräisiä. Pois voidaan
jättää malliin merkityt puhtaat kvintit sekä dominantti-11:n luonnollinen
nooni ja dominantti-13:n luonnollinen nooni/undesimi. Puuttuvat palautetaan
`puuttuvat`-listana; täsmälliset osumat tulevat aina ensin, sitten pisteet.
Soinnun `savelluokat` on täysi malli, ei väite todella soivista sävelistä.
Ryhmittely poistaa saman soivan pohjan ja mallin huonommat kirjoitusasut;
tasapisteiset ja eri musiikilliset tulkinnat säilyvät.

Tyylissä sallitut_mallit: null/puuttuva = kaikki, [] = ei yhtään.
Painot: sointusavel, enharmoninen_sointusavel, mahdollinen_hajasavel,
savellajin_ulkopuolinen. Uudet tyylipainot: monimutkaisuus (-0.08 per
kolmannen ylittävä mallisävel), melodian_ulkopuolinen_sointusavel (-0.02 per
soinnun sävelluokka, jota leikkaavissa nuoteissa ei ole), mallipainot
(objekti, mallin tunniste -> lisäpaino; oletus {"5":-0.06,"sus2":-0.03,"sus4":-0.03}).
Tyhjä mallipaino-objekti poistaa oletuspainot. Painot ovat säädettävissä.
Rajoitteet: vain_diatoniset (bool), perus (kirjoitettu sävelluokka tai null),
vaadi_sointusavel (oletus true), vahimmaispisteet (luku tai null), enintaan
(ei-negatiivinen kokonaisluku tai null). Tulosraja leikkaa pistejärjestetyn listan.
Muut rajoitteet eivät ole vielä tuettuja.

Sovitin lukee ja kirjoittaa nykyiset työkalujen syötetyypit (Savel,
Savelluokka, Murtoluku, Nuotti, Savellaji, Sointu, Tyyli, Sointurajoitteet).
Myös Intervalli, Tunnistusasetukset, Perustelu, Sointuehdokas, Saveljoukko,
NuotinRooli ja Sointuehdotus voidaan lukea takaisin C++-rajapinnassa.
Saveljoukko tarkistetaan laskemalla uudelleen neljällä tuetulla
tunnistusasetusten yhdistelmällä; vanhaa JSON-muotoa ei muuteta.
Yksittäisistä ehdotuksista tarkistetaan rakenteet, pistesumma ja sointuasteet.
Ilman alkuperäistä kyselyväliä ja tyyliä niiden laskentaa ei voi todentaa
kokonaan. Takaisinluku koskee nykyisen ytimen tuottamia tuloksia.
Ei Python-integraatiota eikä tulevien tietorakenteiden muunnoksia vielä.

Sointuehdotusten roolikohtaiset kestot summataan ensin murtolukuina.
Jos supistettu summa ei mahdu 32-bittiseen Murtolukuun, käytetään
järjestettyä kompensoitua liukulukusummaa; validia kyselyä ei hylätä
pelkän summan vuoksi. Pisteet ovat edelleen liukulukuja.

## Vertailu ennen 0.1.0:aa

Ks. [vertailu/README.md](vertailu/README.md) ja
[hyvaksytyt_erot.md](vertailu/hyvaksytyt_erot.md). Music21 on vain
paikallisen vertailutyökalun riippuvuus. 0.1.0 odottaa aineistoajoa
ja lopullista ristiinkatselmointia.
