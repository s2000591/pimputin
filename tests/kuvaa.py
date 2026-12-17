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
# Simuloitu oppilas: osa nuoteista vaikeita, virheet tyypillisiä (viereinen viiva, naapuri, oktaavi),
# hypyissä ja apuviivoilla hitaampi, rytmissä vähän etuajassa.
random.seed(3)
vaikeat = {62, 74, 77, 60}
def soita_tehtava(app, viive=700):
    t = nyt_ms()
    for i, e in enumerate(app.tehtava.tapahtumat):
        n = e.savelet[0]
        hidas = 600 if i and abs(app.tehtava.askeleet[i - 1] if app.tehtava.askeleet else 0) >= 3 else 0
        hidas += 500 if n <= 60 or n >= 79 else 0
        t += viive + hidas + random.random() * 300
        if len(e.savelet) == 1 and (n in vaikeat and random.random() < 0.5 or random.random() < 0.06):
            app.nuotti_alas(n + random.choice([3, 4, -3, 1, 2, -2, 12]), t)
            t += 900
        for j, sv in enumerate(e.savelet):
            app.nuotti_alas(sv, t + j * random.choice([8, 20, 35]))
    app.painetut.clear()
app.asetukset.soinnut = True
for k in range(260):
    app.vaihda_tila("note" if k % 3 else "melody")
    soita_tehtava(app)
for k in range(12):
    app.vaihda_tila("rhythm"); app.aloita_rytmi(); app.seuraava_naksu = 99
    for i, ev in enumerate(app.tehtava.tapahtumat):
        app.nuotti_alas(ev.savelet[0], app.rytmi.odotettu(i) - 35 + random.gauss(0, 45))
    app.rytmi.paata(nyt_ms() + 1e9); app.rytmi_valmis(); app.painetut.clear()
app.asetukset.soinnut = False
app.ilmoitus = ("", 0)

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

# 3d) Eteenpäin lukeminen
app.asetukset.ennakko = 2
app.vaihda_tila("melody")
for ev in app.tehtava.tapahtumat[:3]:
    app.nuotti_alas(ev.savelet[0], nyt_ms())
app.painetut.clear()
kuva(app, "6-read-ahead.png")
app.asetukset.ennakko = 0

# 4) Tilastot
app.vaihda_tila("stats")
kuva(app, "4-stats.png")

# 5) Sointu
app.asetukset.soinnut = True
app.asetukset.nuottiavaimet = ("treble", "bass")
app.vaihda_tila("note")
for koko, nimi in ((3, "5-sointu.png"), (2, "5b-intervalli.png")):
    for _ in range(80):
        if len(app.tehtava.tapahtumat[0].savelet) == koko:
            break
        app.uusi_tehtava()
    for j, sv in enumerate(app.tehtava.tapahtumat[0].savelet):
        app.nuotti_alas(sv, nyt_ms() + j * 12)
    app.valmis_hetki = None
    kuva(app, nimi)
    app.uusi_tehtava()
print("ok", kohde)
