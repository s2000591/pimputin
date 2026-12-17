"""Harjoitusten generointi taitomallin mukaan.

Versio 1 on sääntöpohjainen: melodiat liikkuvat enimmäkseen askelin, hyppyjen jälkeen palataan
vastakkaiseen suuntaan, ja fraasi päättyy perussäveleen. Taitomallin painot ohjaavat, mitä
nuotteja harjoituksiin tulee.
"""
import random
from dataclasses import dataclass, field

from . import teoria
from .taito import Taito


@dataclass
class Tapahtuma:
    """Yksi soitettava kohta: alkuhetki ja kesto iskuina, sekä soitettavat sävelet."""
    alku: float
    kesto: float
    savelet: tuple
    asia: str            # taitomallin avain, johon tulos kirjataan


@dataclass
class Tehtava:
    tila: str            # "note" tai "melody"
    avain: str           # "treble" tai "bass"
    savellaji: str
    tapahtumat: list = field(default_factory=list)
    tahdit: int = 1
    rytmiasiat: list = field(default_factory=list)   # tahtien rytmisolut taitomallille

    @property
    def iskuja(self) -> float:
        return self.tahdit * 4.0


@dataclass
class Asetukset:
    nuottiavaimet: tuple = ("treble",)   # ("treble",), ("bass",) tai molemmat
    soinnut: bool = False
    tempo: int = 72


def _valitse_avain(asetukset: Asetukset, rng) -> str:
    return rng.choice(list(asetukset.nuottiavaimet))


def _valitse_savellaji(taito: Taito, rng) -> str:
    lajit = taito.savellajit()
    if len(lajit) == 1:
        return lajit[0]
    return teoria_avain(taito.arvo([f"savellaji:{k}" for k in lajit], rng))


def teoria_avain(asia: str) -> str:
    return asia.split(":", 1)[1]


def nuottitehtava(taito: Taito, asetukset: Asetukset, rng=random) -> Tehtava:
    """Yksi nuotti tai valinnaisesti kolmisointu."""
    avain = _valitse_avain(asetukset, rng)
    laji = _valitse_savellaji(taito, rng)
    alin, ylin = taito.alue(avain)
    if asetukset.soinnut and rng.random() < 0.4:
        soinnut = {}
        for perus in teoria.savellajin_savelet(laji, alin, ylin):
            s = teoria.kolmisointu(perus, laji)
            if s[-1] <= ylin:
                soinnut[f"sointu:{avain}:{laji}:{perus}"] = s
        if soinnut:
            asia = taito.arvo(list(soinnut), rng)
            return Tehtava("note", avain, laji, [Tapahtuma(0, 4, soinnut[asia], asia)])
    savelet = {f"nuotti:{avain}:{n}": n for n in teoria.savellajin_savelet(laji, alin, ylin)}
    asia = taito.arvo(list(savelet), rng)
    return Tehtava("note", avain, laji, [Tapahtuma(0, 4, (savelet[asia],), asia)])


# Askelkokojen todennäköisyydet melodiassa (asteina): askel, terssi, kvartti, kvintti.
ASKELPAINOT = {1: 0.55, 2: 0.25, 3: 0.12, 4: 0.08}


def _tahdin_rytmi(arvot: list, rng, viimeinen: bool) -> list:
    """Täyttää 4/4-tahdin sallituilla nuottiarvoilla. Viimeiseen tahtiin pitkä loppunuotti."""
    if viimeinen and max(arvot) >= 2.0:
        alku = _tahdin_rytmi_osa(arvot, 2.0, rng)
        return alku + [2.0] if alku is not None else [4.0]
    tulos = _tahdin_rytmi_osa(arvot, 4.0, rng)
    return tulos if tulos is not None else [4.0]


def _tahdin_rytmi_osa(arvot: list, pituus: float, rng) -> list | None:
    for _ in range(50):
        jaljella, tulos = pituus, []
        while jaljella > 1e-9:
            # Isku-aikaan sopivat arvot; pisteellinen neljäsosa vain, jos perään mahtuu kahdeksasosa.
            sopivat = [a for a in arvot if a <= jaljella + 1e-9 and not (a == 1.5 and jaljella < 2.0)]
            # Kahdeksasosat pareittain, jotta isku ei mene sekaisin.
            if not sopivat:
                break
            a = rng.choice(sopivat)
            if a == 0.5:
                if jaljella >= 1.0:
                    tulos += [0.5, 0.5]
                    jaljella -= 1.0
                    continue
            if a == 1.5:
                tulos += [1.5, 0.5]
                jaljella -= 2.0
                continue
            tulos.append(a)
            jaljella -= a
        if abs(jaljella) < 1e-9:
            return tulos
    return None


def melodiatehtava(taito: Taito, asetukset: Asetukset, rng=random) -> Tehtava:
    """Lyhyt fraasi (2–4 tahtia), joka päättyy perussäveleen."""
    avain = _valitse_avain(asetukset, rng)
    laji = _valitse_savellaji(taito, rng)
    alin, ylin = taito.alue(avain)
    savelet = teoria.savellajin_savelet(laji, alin, ylin)
    arvot = taito.nuottiarvot()
    tahdit = 2 if taito.tasot["rytmi"] == 0 else rng.choice([2, 2, 4])

    kestot, rytmiasiat = [], []
    for t in range(tahdit):
        r = _tahdin_rytmi(arvot, rng, viimeinen=(t == tahdit - 1))
        kestot += r
        rytmiasiat.append("rytmi:" + "-".join(f"{x:g}" for x in r))

    # Aloitus perussävelen kolmisoinnun sävelestä äänialan keskeltä.
    keski = (alin + ylin) // 2
    perus = teoria.perussavel_pc(laji)
    soinnun_pc = {perus, (perus + 4) % 12, (perus + 7) % 12}
    alku = min((n for n in savelet if n % 12 in soinnun_pc), key=lambda n: abs(n - keski))

    # Loppusävel: äänialaan mahtuva perussävel lähimpänä keskikohtaa. Loppua kohden melodia ohjataan
    # sitä kohti, jottei viimeiseen nuottiin tule iso hyppy.
    loppu = min((n for n in savelet if n % 12 == perus), key=lambda n: abs(n - keski))
    asteindeksi = {n: i for i, n in enumerate(savelet)}

    melodia = [alku]
    edellinen_hyppy = 0
    for i in range(1, len(kestot)):
        nyky = melodia[-1]
        viimeinen = i == len(kestot) - 1
        if viimeinen:
            melodia.append(loppu)
            break
        jaljella = len(kestot) - 1 - i   # montako nuottia tämän jälkeen
        ehdokkaat, painot = [], []
        for koko, p in ASKELPAINOT.items():
            for suunta in (1, -1):
                # Ison hypyn jälkeen palataan askeleella vastakkaiseen suuntaan.
                if abs(edellinen_hyppy) >= 3 and (koko > 1 or suunta == (1 if edellinen_hyppy > 0 else -1)):
                    continue
                n = teoria.asteaskel(nyky, koko * suunta, laji)
                # Loppusävel pitää ehtiä tavoittaa enintään terssin askelin.
                if alin <= n <= ylin and abs(asteindeksi[n] - asteindeksi[loppu]) <= 2 * jaljella:
                    ehdokkaat.append((n, koko * suunta))
                    painot.append(p * taito.paino(f"nuotti:{avain}:{n}") ** 0.7)
        if not ehdokkaat:
            ehdokkaat, painot = [(nyky, 0)], [1.0]
        n, hyppy = rng.choices(ehdokkaat, weights=painot, k=1)[0]
        melodia.append(n)
        edellinen_hyppy = hyppy

    tapahtumat, aika = [], 0.0
    for n, k in zip(melodia, kestot):
        tapahtumat.append(Tapahtuma(aika, k, (n,), f"nuotti:{avain}:{n}"))
        aika += k
    return Tehtava("melody", avain, laji, tapahtumat, tahdit, rytmiasiat)
