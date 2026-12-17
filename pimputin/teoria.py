"""Musiikin perusteet: sävelet MIDI-numeroina, sävellajit, nuotin paikka viivastolla ja soinnut.

Kaikki sävelet ovat MIDI-numeroita (60 = keski-C eli C4). Tämä moduuli ei tiedä mitään piirtämisestä:
se kertoo vain, millä viivaston kohdalla nuotti on ja tarvitaanko etumerkki.
"""
from dataclasses import dataclass

KIRJAIMET = "CDEFGAB"
# Kirjainten sävelluokat (C=0 … B=11)
KIRJAIMEN_PC = [0, 2, 4, 5, 7, 9, 11]

# Sävellajin etumerkit: positiivinen = ylennyksiä, negatiivinen = alennuksia.
SAVELLAJIT = {
    "C": 0, "G": 1, "D": 2, "A": 3, "E": 4,
    "F": -1, "Bb": -2, "Eb": -3, "Ab": -4,
}
YLENNYSJARJESTYS = "FCGDAEB"   # ylennykset lisätään tässä järjestyksessä
ALENNUSJARJESTYS = "BEADGCF"   # alennukset tässä

# Nuottiavainten "alin viiva" diatonisina indekseinä (oktaavi * 7 + kirjain).
# Diskantin alin viiva on E4, basson G2.
ALIN_VIIVA = {"treble": 4 * 7 + 2, "bass": 2 * 7 + 4}

NIMET = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]


def nimi(midi: int) -> str:
    """Selväkielinen nimi, esim. 60 -> 'C4'."""
    return f"{NIMET[midi % 12]}{midi // 12 - 1}"


def etumerkit(savellaji: str) -> dict:
    """Palauttaa sanakirjan kirjain -> muutos (+1 ylennys, -1 alennus) sävellajin etumerkeille."""
    n = SAVELLAJIT[savellaji]
    muutos = {k: 0 for k in KIRJAIMET}
    if n > 0:
        for k in YLENNYSJARJESTYS[:n]:
            muutos[k] = 1
    else:
        for k in ALENNUSJARJESTYS[:-n]:
            muutos[k] = -1
    return muutos


def asteikko(savellaji: str) -> list:
    """Sävellajin duuriasteikon sävelluokat järjestyksessä perussävelestä alkaen."""
    perus = savellaji[0]
    i = KIRJAIMET.index(perus)
    m = etumerkit(savellaji)
    tulos = []
    for j in range(7):
        k = KIRJAIMET[(i + j) % 7]
        tulos.append((KIRJAIMEN_PC[KIRJAIMET.index(k)] + m[k]) % 12)
    return tulos


def perussavel_pc(savellaji: str) -> int:
    return asteikko(savellaji)[0]


@dataclass(frozen=True)
class Paikka:
    """Nuotin paikka: diatoninen indeksi (oktaavi*7+kirjain) ja näytettävä etumerkki."""
    diatoninen: int
    etumerkki: str | None   # None, "#", "b" tai "n" (palautusmerkki)

    def askel(self, avain: str) -> int:
        """Askel viivastolla alimmasta viivasta: 0 = alin viiva, 1 = väli sen yllä, 8 = ylin viiva."""
        return self.diatoninen - ALIN_VIIVA[avain]


def paikka(midi: int, savellaji: str = "C") -> Paikka:
    """Kirjoittaa MIDI-sävelen nuotiksi sävellajissa: mikä kirjain, mikä oktaavi, mikä etumerkki."""
    pc = midi % 12
    m = etumerkit(savellaji)
    # 1) Sävel kuuluu sävellajiin: käytetään sävellajin kirjainta, ei näkyvää etumerkkiä.
    for i, k in enumerate(KIRJAIMET):
        if (KIRJAIMEN_PC[i] + m[k]) % 12 == pc:
            return Paikka(_diatoninen(midi, i, m[k]), None)
    # 2) Luonnollinen sävel, jonka sävellaji muuttaisi: palautusmerkki.
    for i, k in enumerate(KIRJAIMET):
        if KIRJAIMEN_PC[i] == pc:
            return Paikka(_diatoninen(midi, i, 0), "n")
    # 3) Muuten ylennys (ylennyssävellajeissa ja C:ssä) tai alennus (alennussävellajeissa).
    if SAVELLAJIT[savellaji] >= 0:
        i = KIRJAIMEN_PC.index((pc - 1) % 12)
        return Paikka(_diatoninen(midi, i, 1), "#")
    i = KIRJAIMEN_PC.index((pc + 1) % 12)
    return Paikka(_diatoninen(midi, i, -1), "b")


def _diatoninen(midi: int, kirjain: int, muutos: int) -> int:
    oktaavi = (midi - muutos) // 12 - 1
    return oktaavi * 7 + kirjain


def savellajin_savelet(savellaji: str, alin: int, ylin: int) -> list:
    """Kaikki sävellajiin kuuluvat MIDI-sävelet välillä alin..ylin."""
    pcs = set(asteikko(savellaji))
    return [n for n in range(alin, ylin + 1) if n % 12 in pcs]


def asteaskel(midi: int, askelia: int, savellaji: str) -> int:
    """Siirtyy sävellajin asteikolla annetun määrän asteita ylös (+) tai alas (-)."""
    pcs = set(asteikko(savellaji))
    n = midi
    suunta = 1 if askelia > 0 else -1
    for _ in range(abs(askelia)):
        n += suunta
        while n % 12 not in pcs:
            n += suunta
    return n


# Kolmisoinnut sävellajin asteilta (roomalaiset numerot duurissa).
ASTEET = {"I": 0, "ii": 1, "iii": 2, "IV": 3, "V": 4, "vi": 5}


def kolmisointu(perus: int, savellaji: str) -> tuple:
    """Sävellajin oma kolmisointu perusmuodossa annetusta perussävelestä (perus kuuluu sävellajiin)."""
    return (perus, asteaskel(perus, 2, savellaji), asteaskel(perus, 4, savellaji))


def soinnun_nimi(savelet: tuple, savellaji: str) -> str:
    """Kolmisoinnun nimi perussävelen ja terssin mukaan, esim. 'C', 'Am'."""
    perus = savelet[0]
    terssi = (savelet[1] - perus) % 12
    p = paikka(perus, savellaji)
    kirjain = KIRJAIMET[p.diatoninen % 7]
    m = etumerkit(savellaji)[kirjain]
    if p.etumerkki == "#":
        m = 1
    elif p.etumerkki == "b":
        m = -1
    elif p.etumerkki == "n":
        m = 0
    nimi_ = kirjain + {1: "#", -1: "b", 0: ""}[m]
    return nimi_ + ("m" if terssi == 3 else "")
