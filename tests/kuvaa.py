"""Kehitystyökalu: kuvakaappaukset ilman ikkunaa.  python tests/kuvaa.py <kansio>"""
import os, sys, random, tempfile
from pathlib import Path
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import pygame
from pimputin.sovellus import Sovellus
from pimputin.syote import nyt_ms

kohde = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
kohde.mkdir(parents=True, exist_ok=True)
tmp = Path(tempfile.mkdtemp()) / "p.json"

def kuva(app, nimi):
    app.piirra()
    pygame.image.save(app.ruutu, str(kohde / nimi))

app = Sovellus(tiedosto=tmp, nayta=False)
app.rng = random.Random(7)
# Harjoitellaan vähän, jotta taitomallissa on dataa: osa nuoteista "vaikeita".
vaikeat = {62, 74, 77}
for _ in range(120):
    app.vaihda_tila("note")
    e = app.tehtava.tapahtumat[0]
    n = e.savelet[0]
    if n in vaikeat and random.random() < 0.7:
        app.nuotti_alas(n + 1, nyt_ms())
    for s in e.savelet:
        app.nuotti_alas(s, nyt_ms() + 900)
    app.painetut.clear()

# 1) Note-tila: väärä vastaus, oikea näytetään
app.asetukset.nuottiavaimet = ("treble",)
app.vaihda_tila("note")
e = app.tehtava.tapahtumat[0]
app.nuotti_alas(e.savelet[0] + 2, nyt_ms())
kuva(app, "1-note-vaarin.png")

# 2) Melody-tila kaksoisviivastolla, puolivälissä
app.asetukset.nuottiavaimet = ("treble", "bass")
app.taito.tasot["rytmi"] = 2
app.vaihda_tila("melody")
for i, ev in enumerate(app.tehtava.tapahtumat[:4]):
    if i == 2:
        app.nuotti_alas(ev.savelet[0] - 1, nyt_ms())
    app.nuotti_alas(ev.savelet[0], nyt_ms())
app.painetut.clear()
kuva(app, "2-melody.png")

# 3) Rhythm-tila kesken soiton
app.asetukset.nuottiavaimet = ("treble",)
app.vaihda_tila("rhythm")
kuva(app, "3a-rhythm-alku.png")
app.aloita_rytmi()
isku = 60000 / app.asetukset.tempo
app.rytmi.alku_ms = nyt_ms() - 3.3 * isku
app.seuraava_naksu = 99
for i, ev in enumerate(app.tehtava.tapahtumat):
    if ev.alku < 3.2:
        poikkeama = [0, 150, -40, 30, 260][i % 5]
        app.nuotti_alas(ev.savelet[0] + (2 if i == 3 else 0), app.rytmi.odotettu(i) + poikkeama)
app.painetut.clear()
kuva(app, "3b-rhythm-kesken.png")
app.rytmi.paata(nyt_ms() + 1e9)
app.rytmi_valmis()
kuva(app, "3c-rhythm-valmis.png")

# 4) Tilastot
app.vaihda_tila("stats")
kuva(app, "4-stats.png")

# 5) Sointu
app.asetukset.soinnut = True
app.asetukset.nuottiavaimet = ("treble", "bass")
app.vaihda_tila("note")
for _ in range(40):
    if len(app.tehtava.tapahtumat[0].savelet) == 3:
        break
    app.uusi_tehtava()
kuva(app, "5-sointu.png")
print("ok", kohde)
