# Riippumaton vertailu ennen Harmonia 0.1.0:aa

Työkalu ei sävellä mitään eikä muuta partituureja. Se käyttää
harmonia-cli:n nykyistä skeemaa 1. Music21 on vain testiriippuvuus;
versio 9.7.1 on lukittu toistettavuutta varten (https://pypi.org/project/music21/9.7.1/).
Python 3.10 tai uudempi; käytä erillistä virtuaaliympäristöä.

## Windows, repon juuresta PowerShellissä

```powershell
py -m venv "$env:TEMP\pimputin-vertailu"
$py = "$env:TEMP\pimputin-vertailu\Scripts\python.exe"
& $py -m pip install -r harmonia/vertailu/requirements.txt
cmake -S harmonia -B build/harmonia
cmake --build build/harmonia --config Release
ctest --test-dir build/harmonia -C Release --output-on-failure
& $py harmonia/vertailu/vertaa.py --itsekoe
& $py harmonia/vertailu/vertaa.py --cli build/harmonia/Release/harmonia-cli.exe --koraaleja 20 --raportti "$env:TEMP\harmonia-vertailu.json"
```

Linuxilla käytä vastaavaa venvin pythonia ja polkua
`build/harmonia/harmonia-cli`. Laaja ajo: `--koraaleja 371 --kaikki-joukot`.
Yksi CLI-prosessi per erilainen syöte, välimuisti saman ajon aikana.
Koko aineiston ajo on hitaampi kuin 20 koraalin otos.

## Mitä vertaillaan

- Bachin Riemenschneider-järjestyksen ensimmäiset 20 koraalia oletuksena;
  chordify muodostaa soivat hetkelliset joukot. Ei rytmin tasoitusta.
- Soiva 12-bittinen maski, IC1–IC6, alin MIDI, alkuperäisten sävelten
  säilyminen ja ehdokkaiden täsmällinen maski. Kaikki 4096 joukkoa
  erillisenä valinnaisena ajona.
- Yhdeksän vastaavan sointutyypin nimet ja kirjoitettu perussävel:
  löytyykö music21:n tulkinta vaihtoehdoista ja onko se ensimmäinen.
  Muut nimet erillisinä laskureina, ei keksittyä vastaavuutta.
- 12 itse laadittua intervalliparia, myös enharmoniset ja ääritapaukset.
- Ei vielä sävellajin arviota eikä rinnakkaisliikkeiden analyysia, koska
  niiden rajapintoja ei ole toteutettu. Aiempi sävellajivertailu on
  kirjattu erikseen.

Raportti sisältää versiotiedon, laskurit ja erojen sijainnit.
Paluukoodi 1 matemaattisista eroista; musiikilliset tulkintaerot
tarkastetaan erikseen. CLI- tai aineistovirhe keskeyttää ajon eikä
muutu onnistuneeksi vertailuksi. `--itsekoe` testaa vertailun pieniä
apufunktioita ilman music21:tä; se ei korvaa todellista aineistoajoa.

## Lisenssit ja julkaisu

Music21:n ohjelmakoodi on BSD-lisensoitu, mutta korpuksen yksittäisillä
nuottieditioilla on erillisiä ehtoja, myös kaupallisen käytön rajoituksia.
Katso https://music21.org/music21docs/about/about.html.
Työkalu ei sisällä tai jakele korpusta. Tarkista aineiston käyttöoikeus
ennen kaupallisen tuotteen testikäyttöä ja pidä yksittäisten teosten
analyysiraportit paikallisina; repoon vain luvalliset aggregaatit ja
itse laaditut regressiot. Tarvittaessa käytä erikseen luvallista aineistoa.

0.1.0:n hyväksymisehdot: automaattiset testit vihreinä, aineistoajo
suoritettu, matemaattiset erot tutkittu ja nimierot dokumentoitu,
Claude katselmoinut nykyisen ytimen. Ei uusia ominaisuuksia ennen
kehittäjän käytännön käyttökokemuksia.
