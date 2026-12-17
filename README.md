# Pimputin

Adaptiivinen nuotinlukuharjoitusohjelma pianolle: nuotit ruudulle, vastaus MIDI-koskettimilla, ja
ohjelma oppii, missä erehdyt, ja painottaa harjoituksia niihin.

Python + pygame, proof of concept. Versio 0.3.0: [docs/historia.md](docs/historia.md). Suunnitelma: [docs/suunnitelma.md](docs/suunnitelma.md),
näppäimet: [docs/pikanappaimet.md](docs/pikanappaimet.md).

## Käynnistys (Windows)

```
py -m pip install -r requirements.txt
py -m pimputin
```

Kytke MIDI-koskettimisto ennen käynnistystä (tai vaihda syöte F9:llä). Ilman koskettimistoa voi
soittaa tietokoneen näppäimistöllä (Z S X D C … ja Q 2 W 3 E …).

Testit: `py -m pytest tests`

Jatkaa [sightread](https://github.com/s2000591/sightread)-repon suunnitelmaa. Nuottifontti
Bravura (Steinberg, SIL Open Font License, `pimputin/fontit/OFL.txt`).
