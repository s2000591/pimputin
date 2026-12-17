"""PDMX-analyysin testit pienellä itse tehdyllä MusicXML-tiedostolla (ks. tyokalut/pdmx)."""
import sys
import zipfile
from pathlib import Path

import pytest

pytest.importorskip("lxml")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tyokalut" / "pdmx"))
import analyysi  # noqa: E402
import kooste  # noqa: E402


def nuotti(askel, oktaavi, kesto, viivasto, sointu=False):
    return (f"<note>{'<chord/>' if sointu else ''}<pitch><step>{askel}</step><octave>{oktaavi}</octave></pitch>"
            f"<duration>{kesto}</duration><staff>{viivasto}</staff></note>")


def tahti(numero, attribuutit=""):
    # Oikea käsi: neljäsosa, kaksi kahdeksasosaa, puolinuotti. Vasen: kokonuotti C3 + G3 (kvintti).
    oikea = nuotti("C", 5, 2, 1) + nuotti("D", 5, 1, 1) + nuotti("E", 5, 1, 1) + nuotti("G", 5, 4, 1)
    vasen = nuotti("C", 3, 8, 2) + nuotti("G", 3, 8, 2, sointu=True)
    return f'<measure number="{numero}">{attribuutit}{oikea}<backup><duration>8</duration></backup>{vasen}</measure>'


@pytest.fixture
def kappale(tmp_path):
    attribuutit = ("<attributes><divisions>2</divisions><key><fifths>0</fifths></key>"
                   "<time><beats>4</beats><beat-type>4</beat-type></time><staves>2</staves></attributes>")
    xml = ('<?xml version="1.0"?><score-partwise><part id="P1">'
           + tahti(1, attribuutit) + "".join(tahti(i) for i in range(2, 6)) + "</part></score-partwise>")
    polku = tmp_path / "mxl" / "koe.mxl"
    polku.parent.mkdir()
    with zipfile.ZipFile(polku, "w") as z:
        z.writestr("koe.xml", xml)
    return str(polku)


def test_rytmisolut_ja_kadet(kappale):
    t = analyysi.analysoi(kappale)
    assert t["tahtilaji"] == "4/4" and t["tahteja"] == 5
    # Oikea: neljäsosa, kaksi 8-osaa, puolinuotti (soi neljännen iskun yli).
    assert t["tahtikuviot"]["4/4|1|0 , 0 1/2 , 0 , ~"] == 5
    assert t["tahtikuviot"]["4/4|2|0 , ~ , ~ , ~"] == 5
    # Toisella iskulla oikea soittaa kaksi 8-osaa ja vasen pitää.
    assert t["parit"]["4/4|0 1/2|~"] == 5
    # Yhteinen isku vain tahdin alussa; muut kolme iskua ovat oikean käden.
    assert t["yhdessa"] == {"molemmat": 5, "oikea": 15}
    # Vasemman käden ote on kvintti.
    assert t["otteet"]["2:5"] == 5


def test_savellajin_etumerkit():
    assert analyysi.savellajin_muunnokset(2) == {"F": 1, "C": 1}
    assert analyysi.savellajin_muunnokset(-2) == {"B": -1, "E": -1}


def test_parin_tyyppi():
    assert kooste.parin_tyyppi("0", "0") == "sama rytmi"
    assert kooste.parin_tyyppi("0 1/2", "0") == "eri rytmit yhtä aikaa"
    assert kooste.parin_tyyppi("0 1/2", "~") == "oikea soittaa, vasen pitää"
    assert kooste.parin_tyyppi("-", "0") == "vasen soittaa, oikea tauolla"
