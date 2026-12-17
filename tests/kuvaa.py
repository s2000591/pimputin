"""Kehitystyökalu: kuvakaappaukset ilman ikkunaa.  python tests/kuvaa.py <kansio>"""
import os, sys, random, tempfile, time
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
    for i, e in enumerate(list(app.tehtava.tapahtumat)):
        n = e.savelet[0]
        ask = app.tehtava.askeleet
        hidas = 600 if i and ask and i <= len(ask) and abs(ask[i - 1]) >= 3 else 0
        hidas += 500 if n <= 60 or n >= 79 else 0
        t += viive + hidas + random.random() * 300
        if len(e.savelet) == 1 and (n in vaikeat and random.random() < 0.5 or random.random() < 0.06):
            app.nuotti_alas(n + random.choice([3, 4, -3, 1, 2, -2, 12]), t)
            t += 900
        for j, sv in enumerate(e.savelet):
            app.nuotti_alas(sv, t + j * random.choice([8, 20, 35]))
    app.painetut.clear()
def soita_rytmi(app):
    app.aloita_rytmi(); app.seuraava_naksu = 999
    for i, ev in enumerate(app.tehtava.tapahtumat):
        hetki = app.rytmi.odotettu(i) - 25 + random.gauss(0, 40)
        for sv in ev.savelet:
            app.nuotti_alas(sv, hetki)
    app.rytmi.paata(nyt_ms() + 1e9); app.rytmi_valmis(); app.painetut.clear()

# Harjoittelua usealta päivältä (päiväkirjaan), jotta tilastoissa on näytettävää.
oikea_aika = time.time
app.asetukset.soinnut = True
for paiva in (9, 8, 6, 5, 3, 2, 1, 0):
    time.time = lambda p=paiva: oikea_aika() - p * 86400
    for k in range(34):
        app.vaihda_tila("note" if k % 3 else "melody")
        soita_tehtava(app)
        app.valmis_hetki = None
    for k in range(3):
        app.vaihda_tila("rhythm")
        soita_rytmi(app)
time.time = oikea_aika
app.asetukset.soinnut = False
app.ilmoitukset = []
app.yhteenveto = None

# 1) Note-tila: väärä vastaus, oikea näytetään
app.asetukset.nuottiavaimet = ("treble",)
app.vaihda_tila("note")
e = app.tehtava.tapahtumat[0]
app.nuotti_alas(e.savelet[0] + 2, nyt_ms())
kuva(app, "1-note-vaarin.png")

# 2) Melody-tila kaksoisviivastolla, puolivälissä, sävellajin värit päällä
app.asetukset.nuottiavaimet = ("treble", "bass")
app.taito.tasot.update(rytmi=5, savellaji=7)
app.savellajivarit = "on"
app.asetukset.tahtilaji = "4/4"
for _ in range(60):
    app.vaihda_tila("melody")
    if app.tehtava.savellaji in ("D", "Bb") and app.tehtava.tahdit == 4:
        break
for i, ev in enumerate(app.tehtava.tapahtumat[:4]):
    if i == 2:
        app.nuotti_alas(ev.savelet[0] - 1, nyt_ms())
    app.nuotti_alas(ev.savelet[0], nyt_ms())
app.painetut.clear(); app.ilmoitukset = []
kuva(app, "2-melody.png")
app.savellajivarit = "off"

# 3) Rhythm-tila kesken soiton, 6/8
app.asetukset.nuottiavaimet = ("treble",)
app.asetukset.tahtilaji = "6/8"
app.vaihda_tila("rhythm")
kuva(app, "3a-rhythm-alku.png")
app.aloita_rytmi()
nelj = 60000 / app.asetukset.tempo
app.rytmi.alku_ms = nyt_ms() - 3.3 * nelj
app.seuraava_naksu = 999
for i, ev in enumerate(app.tehtava.tapahtumat):
    if ev.alku < 3.2:
        poikkeama = [0, 150, -40, 30, 260][i % 5]
        app.nuotti_alas(ev.savelet[0] + (2 if i == 3 else 0), app.rytmi.odotettu(i) + poikkeama)
app.painetut.clear()
kuva(app, "3b-rhythm-kesken.png")
app.rytmi.paata(nyt_ms() + 1e9)
app.rytmi_valmis()
app.ilmoitukset = []
kuva(app, "3c-rhythm-valmis.png")
app.asetukset.tahtilaji = "auto"

# 6) Eteenpäin lukeminen
app.asetukset.ennakko = 2
app.vaihda_tila("melody")
for ev in app.tehtava.tapahtumat[:3]:
    app.nuotti_alas(ev.savelet[0], nyt_ms())
app.painetut.clear()
kuva(app, "6-read-ahead.png")
app.asetukset.ennakko = 0

# 7) Kädet yhdessä
app.taito.tasot["kadet"] = 2
app.vaihda_tila("melody")
app.vaihda_kadet()
for _ in range(40):
    if app.tehtava.kadet == "2v1" and app.tehtava.tahdit == 4:
        break
    app.uusi_tehtava()
for ev in app.tehtava.tapahtumat[:3]:
    for sv in ev.savelet:
        app.nuotti_alas(sv, nyt_ms())
app.painetut.clear(); app.ilmoitukset = []
kuva(app, "7-hands.png")
app.vaihda_kadet()

# 8) Oikea katkelma
app.asetukset.nuottiavaimet = ("treble", "bass")
app.vaihda_tila("piece")
for k in app.katkelmat:
    if "Minuet" in k.nimi or "Menuet" in k.nimi:
        app.aloita_kappale(k); app.uusi_tehtava(); break
for ev in app.tehtava.tapahtumat[:5]:
    for sv in ev.savelet:
        app.nuotti_alas(sv, nyt_ms())
app.painetut.clear(); app.ilmoitukset = []
kuva(app, "8-piece.png")
# soitetaan muutama katkelma loppuun, jotta tilastoissa näkyy opittuja
for _ in range(5):
    app.vaihda_tila("piece")
    while True:
        soita_tehtava(app, viive=300)
        if not app.jono:
            break
        app.uusi_tehtava()

# 4) Tilastot, molemmat sivut
app.ilmoitukset = []
app.yhteenveto = None
app.tila = "note"; app.vaihda_tila("stats")
kuva(app, "4-stats.png")
app.vaihda_tila("stats")
kuva(app, "4b-journey.png")

# 9) Yhteenveto
app.tila = "melody"; app.uusi_tehtava()
app.nayta_yhteenveto()
kuva(app, "9-summary.png")
app.yhteenveto = None

# 5) Sointu
app.asetukset.soinnut = True
app.asetukset.nuottiavaimet = ("treble", "bass")
app.vaihda_tila("note")
for koko, nimi in ((3, "5-sointu.png"), (2, "5b-intervalli.png")):
    for _ in range(80):
        if len(app.tehtava.tapahtumat[0].savelet) == koko and app.tehtava.tila == "note":
            break
        app.uusi_tehtava()
    for j, sv in enumerate(app.tehtava.tapahtumat[0].savelet):
        app.nuotti_alas(sv, nyt_ms() + j * 12)
    app.valmis_hetki = None
    app.ilmoitukset = []
    kuva(app, nimi)
    app.uusi_tehtava()
print("ok", kohde, "kierros", app.taito.kierros, app.taito.tasot)
