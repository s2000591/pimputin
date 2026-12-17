"""Vertaa nykyistä harmonia-cli:tä music21:n analyysiin, ei sävellysgenerointia."""
from __future__ import annotations

import argparse
from collections import Counter
from functools import lru_cache
from itertools import islice
import json
from pathlib import Path
import subprocess
import sys
import unittest


def savelnimi(savel):
    """music21:n alennusmerkki -> b; negatiivista oktaavia ei muuteta."""
    return savel.name.replace("-", "b") + str(savel.octave)


def luokkanimi(savel):
    return savel.name.replace("-", "b")


def tarkista_joukko(tulos, maski, vektori, basso_midi, midi_nimesta):
    """Objektiiviset suureet; enharmoninen tasabasso saa olla eri kirjoitusasu."""
    erot = []
    if tulos["savelluokkajoukko"] != maski:
        erot.append("maski")
    if tulos["intervalliluokat"] != list(vektori):
        erot.append("intervallivektori")
    basso = tulos["basso"]
    if basso is None or midi_nimesta(basso) != basso_midi:
        erot.append("basso")
    return erot


# Vain yksiselitteisesti vastaavat nimet. Muut music21:n sointutyypit
# raportoidaan erikseen, ei tulkita automaattisesti puuttuvaksi tueksi.
MALLIT = {
    "major triad": "duuri",
    "minor triad": "m",
    "diminished triad": "dim",
    "augmented triad": "aug",
    "dominant seventh chord": "7",
    "major seventh chord": "maj7",
    "minor seventh chord": "m7",
    "half-diminished seventh chord": "m7b5",
    "diminished seventh chord": "dim7",
}


def sama_tulkinta(ehdokas, perus, malli):
    return (ehdokas["sointu"]["perus"] == perus
            and ehdokas["sointu"]["malli"] == malli)


def intervallinimi(tulos):
    """music21:n lyhyt intervallinimi, ilman nousu-/laskusuuntaa."""
    laatu = tulos["laatu"]
    etu = {"puhdas": "P", "suuri": "M", "pieni": "m"}.get(laatu)
    if etu is None:
        etu = {"ylinouseva": "A", "vähennetty": "d"}[laatu] * tulos["kertaluku"]
    return etu + str(tulos["asteet"])


def cli_kutsu(cli, komento, pyynto):
    """Yksi prosessi, yksi JSON-vastaus. Virheet eivät ole vertailueroja."""
    prosessi = subprocess.run(
        [str(cli), komento], input=json.dumps({"schema": 1, **pyynto}),
        text=True, encoding="utf-8", capture_output=True, timeout=30, check=False,
    )
    if prosessi.returncode or prosessi.stderr.strip():
        raise RuntimeError(f"CLI {komento}: {prosessi.returncode}: "
                           f"{prosessi.stderr.strip()} {prosessi.stdout[:500]}")
    vastaus = json.loads(prosessi.stdout)
    if vastaus.get("schema") != 1 or vastaus.get("ok") is not True:
        raise RuntimeError(f"Virheellinen CLI-vastaus: {vastaus}")
    return vastaus["tulos"]


def vertaa(cli, koraaleja, kaikki_joukot):
    # Kehitystyökalun riippuvuus, ei Pimputtimen ajonaikainen vaatimus.
    import music21
    from music21 import chord, corpus, interval, pitch

    @lru_cache(maxsize=16384)
    def analysoi(nimet):
        return cli_kutsu(cli, "analysoi_saveljoukko", {
            "savelet": nimet,
            "asetukset": {"salli_vajaat": False, "ryhmittele_enharmoniset": False},
        })

    @lru_cache(maxsize=512)
    def midi_nimesta(nimi):
        # Muodostetaan Pitch kentistä, jotta C-1 ei tarkoita Cb1.
        import re
        osuma = re.fullmatch(r"([CDEFGAB])([#b]{0,2})(-?\d+)", nimi)
        if osuma is None:
            raise ValueError(f"Tuntematon sävelnimi: {nimi}")
        kirjain, merkit, oktaavi = osuma.groups()
        p = pitch.Pitch()
        p.step = kirjain
        p.accidental = merkit.count("#") - merkit.count("b")
        p.octave = int(oktaavi)
        return p.midi

    laskurit = Counter()
    muut_nimet = Counter()
    erot = []

    def vertaa_sointia(saveltiedot, paikka, tulkinnat=True):
        nimet = tuple(savelnimi(p) for p in saveltiedot)
        sointu = chord.Chord(saveltiedot)
        tulos = analysoi(nimet)
        maski = sum(1 << pc for pc in set(sointu.pitchClasses))
        poikkeamat = tarkista_joukko(
            tulos, maski, sointu.intervalVector,
            min(p.midi for p in saveltiedot), midi_nimesta,
        )
        laskurit["joukot"] += 1
        if tulos["savelet"] != list(nimet):
            poikkeamat.append("alkuperäiset sävelet")
        for ehdokas in tulos["vaihtoehdot"]:
            # Tunnistus on tässä ajossa nimenomaan täsmällinen.
            mallimaski = sum(1 << pc for pc in {
                midi_nimesta(nimi + "4") % 12
                for nimi in ehdokas["sointu"]["savelluokat"]
            })
            if mallimaski != maski or ehdokas["puuttuvat"]:
                poikkeamat.append("virheellinen täsmäosuma")
        if poikkeamat:
            laskurit["matemaattiset_erot"] += 1
            erot.append({"laji": "matemaattinen", "paikka": paikka,
                         "erot": sorted(set(poikkeamat))})
        if not tulkinnat:
            return

        ehdokkaat = tulos["vaihtoehdot"]
        laskurit["koraalien_soinnit"] += 1
        if ehdokkaat:
            laskurit["harmonian_nimeamat"] += 1
        malli = MALLIT.get(sointu.commonName)
        if malli is None:
            muut_nimet[sointu.commonName] += 1
            laskurit["ei_suoraa_nimivertailua"] += 1
            return
        perus = luokkanimi(sointu.root())
        laskurit["verrattavat_soinnut"] += 1
        if any(sama_tulkinta(e, perus, malli) for e in ehdokkaat):
            laskurit["music21_tulkinta_joukossa"] += 1
            if sama_tulkinta(ehdokkaat[0], perus, malli):
                laskurit["music21_tulkinta_ensimmaisena"] += 1
            else:
                laskurit["jarjestyserot"] += 1
                erot.append({"laji": "jarjestys", "paikka": paikka,
                             "music21": [perus, malli],
                             "harmonia": ehdokkaat[0]["sointu"]["merkki"]})
        else:
            laskurit["tulkintaerot"] += 1
            erot.append({"laji": "tulkinta", "paikka": paikka,
                         "music21": [perus, malli],
                         "harmonia": [e["sointu"]["merkki"] for e in ehdokkaat]})

    # Koraalit Riemenschneider-järjestyksessä, alkuperäinen kirjoitusasu ja
    # rekisteri chordifyssa. Ei tasata rytmiä eikä arvata puuttuvia ääniä.
    for tunniste in islice(corpus.chorales.Iterator(returnType="filename"), koraaleja):
        teos = corpus.parse(tunniste)
        laskurit["koraalit"] += 1
        taso = teos.chordify(removeRedundantPitches=False).flatten()
        for kohta in taso.notes:
            if kohta.duration.quarterLength <= 0:
                laskurit["ohitetut_nollakestot"] += 1
                continue
            if not kohta.pitches:
                raise RuntimeError(f"Tyhjä soiva kohta: {tunniste}")
            paikka = {"teos": tunniste, "alku": str(kohta.offset)}
            vertaa_sointia(kohta.pitches, paikka)

    if laskurit["koraalien_soinnit"] == 0:
        raise RuntimeError("Ei yhtään verrattavaa koraalin soivaa kohtaa")

    if kaikki_joukot:
        nimet = ("C4", "D-4", "D4", "E-4", "E4", "F4", "F#4",
                 "G4", "A-4", "A4", "B-4", "B4")
        # Tyhjän joukon music21-tulkinta ei ole tarpeen; nollavektori on määritelmä.
        tyhja = analysoi(())
        laskurit["joukot"] += 1
        if (tyhja["savelluokkajoukko"] != 0 or tyhja["intervalliluokat"] != [0]*6
                or tyhja["basso"] is not None or tyhja["savelet"] or tyhja["vaihtoehdot"]):
            laskurit["matemaattiset_erot"] += 1
            erot.append({"laji": "matemaattinen", "paikka": {"maski": 0}})
        for maski in range(1, 4096):
            vertaa_sointia(tuple(pitch.Pitch(nimet[i]) for i in range(12)
                                  if maski & (1 << i)), {"maski": maski}, False)

    # Erilliset itse laaditut intervallit, ei korpuksesta kopioituja nuotteja.
    parit = [
        ("C4", "C4"), ("C4", "Eb4"), ("C4", "E4"), ("C4", "F#4"),
        ("C4", "Gb4"), ("C4", "G3"), ("C4", "C5"), ("C4", "D5"),
        ("C#4", "C4"), ("C4", "C#4"), ("B##3", "Fbb4"), ("C4", "B#3"),
    ]

    def m21_savel(nimi):
        p = pitch.Pitch(nimi.replace("b", "-"))
        return p

    for alku, loppu in parit:
        tulos = cli_kutsu(cli, "intervalli", {"alku": alku, "loppu": loppu})
        laskurit["intervallit"] += 1
        a, b = m21_savel(alku), m21_savel(loppu)
        if tulos["puolisavelet"] != b.midi - a.midi:
            laskurit["matemaattiset_erot"] += 1
            erot.append({"laji": "matemaattinen_intervalli", "pari": [alku, loppu]})
        try:
            vertailu = interval.Interval(a, b)
            nimi = vertailu.name
        except interval.IntervalException as e:
            laskurit["music21_intervallipoikkeukset"] += 1
            erot.append({"laji": "music21_poikkeus", "pari": [alku, loppu],
                         "viesti": str(e)})
            continue
        oma = intervallinimi(tulos)
        if nimi != oma:
            laskurit["intervallin_nimierot"] += 1
            erot.append({"laji": "intervalli", "pari": [alku, loppu],
                         "music21": nimi, "harmonia": oma})

    return {
        "music21": music21.__version__,
        "cli": str(cli),
        "koraalipyynto": koraaleja,
        "kaikki_joukot": kaikki_joukot,
        "laskurit": dict(laskurit),
        "muut_music21_sointunimet": dict(muut_nimet),
        "erot": erot,
    }


class VertailunTestit(unittest.TestCase):
    """Vertailulogiikan testit ilman music21:tä tai käännettyä CLI:tä."""

    def test_savelnimi(self):
        from types import SimpleNamespace
        self.assertEqual(savelnimi(SimpleNamespace(name="B--", octave=3)), "Bbb3")
        self.assertEqual(savelnimi(SimpleNamespace(name="C", octave=-1)), "C-1")

    def test_intervalli(self):
        self.assertEqual(intervallinimi({"laatu": "pieni", "kertaluku": 0, "asteet": 3}), "m3")
        self.assertEqual(intervallinimi({"laatu": "vähennetty", "kertaluku": 2, "asteet": 5}), "dd5")

    def test_joukko(self):
        tulos = {"savelluokkajoukko": 145, "intervalliluokat": [0, 0, 1, 1, 1, 0],
                 "basso": "C4"}
        self.assertEqual(tarkista_joukko(tulos, 145, [0, 0, 1, 1, 1, 0], 60, lambda _: 60), [])
        self.assertEqual(tarkista_joukko(tulos, 0, [0]*6, 61, lambda _: 60),
                         ["maski", "intervallivektori", "basso"])

    def test_tulkinta(self):
        ehdokas = {"sointu": {"perus": "C", "malli": "duuri"}}
        self.assertTrue(sama_tulkinta(ehdokas, "C", "duuri"))
        self.assertFalse(sama_tulkinta(ehdokas, "B#", "duuri"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cli", type=Path)
    parser.add_argument("--koraaleja", type=int, default=20)
    parser.add_argument("--kaikki-joukot", action="store_true")
    parser.add_argument("--raportti", type=Path)
    parser.add_argument("--itsekoe", action="store_true")
    args = parser.parse_args()
    if args.itsekoe:
        tulos = unittest.TextTestRunner(verbosity=2).run(
            unittest.defaultTestLoader.loadTestsFromTestCase(VertailunTestit))
        return 0 if tulos.wasSuccessful() else 1
    if args.cli is None or not args.cli.is_file() or not 1 <= args.koraaleja <= 371:
        parser.error("--cli pitää osoittaa tiedostoon, --koraaleja 1...371")
    raportti = vertaa(args.cli.resolve(), args.koraaleja, args.kaikki_joukot)
    if args.raportti:
        # Käyttäjä valitsee paikallisen tiedoston; ei automaattista repoon tallennusta.
        args.raportti.write_text(json.dumps(raportti, ensure_ascii=False, indent=2) + "\n",
                                 encoding="utf-8")
    print(json.dumps({k: v for k, v in raportti.items() if k != "erot"},
                     ensure_ascii=False, indent=2))
    print("Yksittäisiä eromerkintöjä:", len(raportti["erot"]))
    if not args.raportti:
        print("Anna --raportti paikallisen erittelyn tallentamiseen.")
    # Tulkintaero ei ole automaattisesti ohjelmavirhe.
    return 1 if raportti["laskurit"].get("matemaattiset_erot", 0) else 0


if __name__ == "__main__":
    sys.exit(main())
