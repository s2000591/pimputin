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
    # Mollit (luonnollinen molli: samat etumerkit kuin rinnakkaisduurissa)
    "Am": 0, "Em": 1, "Bm": 2, "Dm": -1, "Gm": -2, "Cm": -3,
}


def on_molli(savellaji: str) -> bool:
    return savellaji.endswith("m")


def savellajin_nimi(savellaji: str) -> str:
    """Näytettävä nimi, esim. 'Am' -> 'A minor'."""
    return f"{savellaji[:-1]} minor" if on_molli(savellaji) else f"{savellaji} major"


def perussointu_pc(savellaji: str) -> set:
    """Perussoinnun sävelluokat (duurissa suuri terssi, mollissa pieni)."""
    p = perussavel_pc(savellaji)
    return {p, (p + (3 if on_molli(savellaji) else 4)) % 12, (p + 7) % 12}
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
    """Sävellajin asteikon (duuri tai luonnollinen molli) sävelluokat perussävelestä alkaen."""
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


# --- otteet: kahden äänen intervallit ja kolmisoinnut käännöksineen -------------------------------

INTERVALLIT = {1: "second", 2: "third", 3: "fourth", 4: "fifth", 5: "sixth", 6: "seventh", 7: "octave"}
# Otteen muodot asteina alimmasta sävelestä: kahden äänen otteet ja kolmisoinnun asennot.
MUODOT = {
    "3": (2,), "6": (5,), "8": (7,), "5": (4,), "4": (3,),
    "R": (2, 4),      # perusmuoto
    "1": (2, 5),      # 1. käännös (terssi alimpana)
    "2": (3, 5),      # 2. käännös (kvintti alimpana)
}


def ote(alin: int, muoto: str, savellaji: str) -> tuple:
    """Rakentaa otteen alimmasta sävelestä sävellajin asteilla."""
    return (alin,) + tuple(asteaskel(alin, a, savellaji) for a in MUODOT[muoto])


def savelen_nimi(midi: int, savellaji: str) -> str:
    """Sävelen nimi niin kuin se on kirjoitettu sävellajissa, esim. Bb3 eikä A#3."""
    p = paikka(midi, savellaji)
    kirjain = KIRJAIMET[p.diatoninen % 7]
    muutos = etumerkit(savellaji)[kirjain]
    if p.etumerkki:
        muutos = {"#": 1, "b": -1, "n": 0}[p.etumerkki]
    return f"{kirjain}{ {1: '#', -1: 'b', 0: ''}[muutos]}{p.diatoninen // 7}"


def otteen_nimi(savelet: tuple, savellaji: str) -> str:
    """'C4', 'third C4-E4' tai 'Am chord (1st inversion)'."""
    if len(savelet) == 1:
        return savelen_nimi(savelet[0], savellaji)
    if len(savelet) == 2:
        vali = paikka(savelet[1], savellaji).diatoninen - paikka(savelet[0], savellaji).diatoninen
        return (f"{INTERVALLIT.get(vali, 'interval')} "
                f"{savelen_nimi(savelet[0], savellaji)}-{savelen_nimi(savelet[1], savellaji)}")
    # Kolmisointu: etsitään perussävel, jonka päälle muut ovat terssin ja kvintin päässä.
    for i, perus in enumerate(savelet):
        muut = sorted((n - perus) % 12 for n in savelet if n != perus)
        if muut in ([3, 7], [4, 7], [3, 6]):
            laatu = "m" if muut[0] == 3 and muut[1] == 7 else ("dim" if muut[1] == 6 else "")
            nimi_ = savelen_nimi(perus, savellaji).rstrip("0123456789") + laatu
            asento = ["", " (2nd inversion)", " (1st inversion)"][i]
            return f"{nimi_} chord{asento}"
    return "chord"


# --- virheiden luokittelu -------------------------------------------------------------------------

def virhetyyppi(tavoite: int, soitettu: int, avain: str, savellaji: str = "C",
                molemmat_avaimet: bool = False) -> str:
    """Luokittelee väärän sävelen: mistä virhe todennäköisesti johtuu.

    - accidental: oikea viivaston paikka, mutta etumerkki unohtui tai tuli ylimääräinen
    - octave:     oikea sävel väärästä oktaavista
    - clef:       luettu toisen nuottiavaimen mukaan
    - step:       viereinen kosketin (sormi lipsahti tai viiva/väli meni yhdellä ohi)
    - third:      luettu viereiseksi viivaksi tai väliksi (tyypillinen lukuvirhe)
    - far:        kaukana oikeasta
    """
    ero = soitettu - tavoite
    d = paikka(soitettu, savellaji).diatoninen - paikka(tavoite, savellaji).diatoninen
    if d == 0 and abs(ero) <= 2:
        return "accidental"
    if ero % 12 == 0:
        return "octave"
    if molemmat_avaimet:
        # Diskanttinuotti bassoavaimen mukaan luettuna on 12 astetta alempana (tai oktaavia vaille),
        # bassonuotti diskantin mukaan 12 astetta ylempänä.
        odotettu = -12 if avain == "treble" else 12
        if d in (odotettu, odotettu + 7, odotettu - 7) and abs(d) != 2:
            return "clef"
    if abs(d) == 1:
        return "step"
    if abs(d) == 2:
        return "third"
    return "far"


# --- kuviot: neljän nuotin muodot -----------------------------------------------------------------

def kuvio(askeleet: tuple) -> str:
    """Luokittelee kolmen peräkkäisen asteaskeleen muodon (GiantMIDI-aineiston yleisimmät)."""
    a, b, c = askeleet
    if a == b == c == 0:
        return "repeat"
    if a == b == c == 1:
        return "scale up"
    if a == b == c == -1:
        return "scale down"
    if abs(a) == 1 and b == -a and c == a:
        return "neighbour"            # heiluri: ylös-alas-ylös
    if all(abs(x) == 2 for x in (a, b, c)) and (a == b == c or (b == -a and c == a)):
        return "thirds"               # murtosointu tai terssiheiluri
    if max(abs(a), abs(b), abs(c)) >= 3:
        return "leap"
    if all(abs(x) <= 1 for x in (a, b, c)):
        return "turn"                 # askelia, suunta vaihtuu
    return "mixed"


# --- tahtilajit -----------------------------------------------------------------------------------

def tahdin_pituus(tahtilaji: tuple) -> float:
    """Tahdin pituus neljäsosina: 4/4 -> 4, 3/4 -> 3, 6/8 -> 3."""
    return tahtilaji[0] * 4 / tahtilaji[1]


def iskun_pituus(tahtilaji: tuple) -> float:
    """Iskun pituus neljäsosina. Kolmijakoisissa (6/8, 9/8, 12/8) isku on pisteellinen neljäsosa."""
    n, d = tahtilaji
    if d == 8 and n in (6, 9, 12):
        return 1.5
    return 4 / d


def tahtilaji_tekstista(teksti: str) -> tuple:
    """'3/4' -> (3, 4)"""
    n, d = teksti.split("/")
    return int(n), int(d)


# --- valmiiksi kirjoitetut nuotit (oikeat katkelmat) ---------------------------------------------

# Etumerkintä (kvinttien määrä) -> duurisävellajin nimi. Katkelmista tiedetään vain etumerkintä.
KVINTIT_DUURI = {n: k for k, n in SAVELLAJIT.items() if not on_molli(k)}


def nimesta(nimi_: str, savellaji: str):
    """Jäsentää kirjoitetun nuotin, esim. 'F#4' tai 'Bb3'. Palauttaa (MIDI-numero, Paikka).

    Toisin kuin paikka(), tämä säilyttää alkuperäisen kirjoitusasun (Bb ei muutu A#:ksi).
    Kaksoisylennyksiä ja -alennuksia ei tueta: palauttaa None.
    """
    kirjain, loppu = nimi_[0], nimi_[1:]
    muutos = 0
    while loppu and loppu[0] in "#b":
        muutos += 1 if loppu[0] == "#" else -1
        loppu = loppu[1:]
    if abs(muutos) > 1 or kirjain not in KIRJAIMET:
        return None
    oktaavi = int(loppu)
    i = KIRJAIMET.index(kirjain)
    midi = (oktaavi + 1) * 12 + KIRJAIMEN_PC[i] + muutos
    if muutos == etumerkit(savellaji)[kirjain]:
        merkki = None                       # sävellajin oma etumerkki: ei näkyvää merkkiä
    else:
        merkki = {0: "n", 1: "#", -1: "b"}[muutos]
    return midi, Paikka(oktaavi * 7 + i, merkki)
