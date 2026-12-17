"""Koko ohjelman savutestit ilman ikkunaa: tilat, asetukset, tallennus ja loki."""
import os
import random

import pytest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
pygame = pytest.importorskip("pygame")

from pimputin import sovellus, tallennus  # noqa: E402
from pimputin.sovellus import Sovellus  # noqa: E402
from pimputin.syote import nyt_ms  # noqa: E402


@pytest.fixture
def app(tmp_path):
    a = Sovellus(tiedosto=tmp_path / "p.json", nayta=False)
    a.rng = random.Random(1)
    return a


def soita(app, virhe_kohdassa=None):
    """Soittaa nykyisen tehtävän oikein (tai yhden virheen kanssa)."""
    t = nyt_ms()
    for i, e in enumerate(list(app.tehtava.tapahtumat)):
        t += 600
        if i == virhe_kohdassa:
            app.nuotti_alas(max(e.savelet) + 1, t)
            t += 400
        for n in e.savelet:
            app.nuotti_alas(n, t)
    app.painetut.clear()


def soita_rytmi(app):
    app.aloita_rytmi()
    app.seuraava_naksu = 10 ** 6
    for i, e in enumerate(app.tehtava.tapahtumat):
        for n in e.savelet:
            app.nuotti_alas(n, app.rytmi.odotettu(i) + 10)
    app.rytmi.paata(nyt_ms() + 1e9)
    app.rytmi_valmis()


def test_kaikki_tilat_piirtyvat_ja_toimivat(app):
    for tila in ("note", "melody", "piece"):
        app.vaihda_tila(tila)
        for kierros in range(4):
            soita(app, virhe_kohdassa=0 if kierros == 1 else None)
            app.piirra()
            app.uusi_tehtava()
    app.vaihda_tila("rhythm")
    soita_rytmi(app)
    app.piirra()
    for _ in range(2):                      # molemmat tilastosivut
        app.vaihda_tila("stats")
        app.piirra()
    app.nayta_yhteenveto()
    app.piirra()
    assert app.yhteenveto and app.taito.kierros >= 10


def test_tahtilajit_kadet_ja_varit(app):
    app.taito.tasot.update(rytmi=7, savellaji=6, kadet=3)
    app.vaihda_kadet()
    assert app.asetukset.nuottiavaimet == ("treble", "bass") and app.tila == "melody"
    for _ in range(6):                      # auto, 4/4, 3/4, 6/8, 2/4 ja takaisin
        app.vaihda_tahtilaji()
        app.vaihda_savellajivarit()
        soita(app)
        app.piirra()
        app.vaihda_tila("rhythm")
        soita_rytmi(app)
        app.piirra()
        app.vaihda_tila("melody")
    assert any(k.startswith("kadet:") for k in app.taito.asiat)
    # Kun toinen nuottiavain kytketään pois, kädet yhdessä ei voi jäädä päälle.
    app.vaihda_avain("bass")
    assert not app.asetukset.kadet


def test_virhe_nollaa_putken_ja_oikeat_kasvattavat(app, monkeypatch):
    monkeypatch.setattr(sovellus, "BONUKSEN_TODENNAKOISYYS", 0)     # ei yllätyskatkelmia tähän testiin
    app.vaihda_tila("note")
    for _ in range(6):
        soita(app)
        app.uusi_tehtava()
    assert app.putki == 6 and app.paras_putki == 6
    soita(app, virhe_kohdassa=0)
    assert app.putki == 0 and app.paras_putki == 6


def test_katkelma_soitetaan_ruutu_kerrallaan(app):
    app.vaihda_tila("piece")
    k = app.kappale
    ruutuja = 1 + len(app.jono)
    for _ in range(ruutuja):
        soita(app)
        if app.jono:
            app.uusi_tehtava()
    assert app.taito.asia(k.asia).n == 1 and app.opittu(k)
    assert "Learned" in app.viesti


def test_bonuskatkelma_palaa_takaisin_harjoitukseen(app):
    app.vaihda_tila("melody")
    app.bonus = True
    app.uusi_tehtava()
    assert app.tehtava.tila == "piece" and app.tila == "melody"
    soita(app)
    app.uusi_tehtava()
    assert app.tehtava.tila == "melody"


def test_tallennus_ja_loki(app, tmp_path):
    app.vaihda_tila("melody")
    soita(app)
    app.vaihda_savellajivarit()
    app.vaihda_tahtilaji()
    app.tallenna()
    loki = tallennus.lue_loki(tmp_path / "p-loki.jsonl")
    assert len(loki) >= len(app.tehtava.tapahtumat) and {"t", "a", "ok", "ms", "tila"} <= set(loki[0])
    b = Sovellus(tiedosto=tmp_path / "p.json", nayta=False)
    assert b.savellajivarit == "on" and b.asetukset.tahtilaji == "4/4"
    assert b.taito.kierros == app.taito.kierros and len(b.paivakirja.sessiot) == 1


def test_savellajin_varit_learn_haipyvat(app):
    app.savellajivarit = "learn"
    app.vaihda_tila("melody")
    assert app.varit_paalla()
    for _ in range(45):
        app.taito.kirjaa(f"savellaji:{app.tehtava.savellaji}", True, laske=False)
    assert not app.varit_paalla()


def test_autotempo(app):
    app.vaihda_tila("rhythm")
    tempo = app.asetukset.tempo
    soita_rytmi(app)
    assert app.asetukset.tempo == tempo + 2
    app.asetukset.autotempo = False
    app.uusi_tehtava()
    soita_rytmi(app)
    assert app.asetukset.tempo == tempo + 2
