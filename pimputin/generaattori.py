"""Harjoitusten generointi taitomallin mukaan.

Versio 1 on sääntöpohjainen: melodiat liikkuvat enimmäkseen askelin, hyppyjen jälkeen palataan
vastakkaiseen suuntaan, ja fraasi päättyy perussäveleen. Taitomallin painot ohjaavat, mitä
nuotteja harjoituksiin tulee.
"""
import json
import random
from dataclasses import dataclass, field
from pathlib import Path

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
    askeleet: list = field(default_factory=list)     # melodian asteaskeleet (kuvioiden tunnistukseen)

    @property
    def iskuja(self) -> float:
        return self.tahdit * 4.0


@dataclass
class Asetukset:
    nuottiavaimet: tuple = ("treble",)   # ("treble",), ("bass",) tai molemmat
    soinnut: bool = False
    tempo: int = 72
    ennakko: int = 0     # eteenpäin lukeminen: montako nuottia soittokohdasta eteenpäin on piilossa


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
    """Yksi nuotti tai valinnaisesti ote: kahden äänen intervalli tai kolmisointu käännöksineen.

    Aineistossa noin 70 % yhden käden otteista on kahden äänen otteita (oktaavi, terssit, sekstit),
    ja kolmisoinnun käännökset ovat lähes yhtä yleisiä kuin perusmuoto, joten kaikki ovat mukana.
    """
    avain = _valitse_avain(asetukset, rng)
    laji = _valitse_savellaji(taito, rng)
    alin, ylin = taito.alue(avain)
    if asetukset.soinnut and rng.random() < 0.45:
        otteet = {}
        for pohja in teoria.savellajin_savelet(laji, alin, ylin):
            for muoto in teoria.MUODOT:
                s = teoria.ote(pohja, muoto, laji)
                if s[-1] <= ylin:
                    otteet[f"sointu:{avain}:{laji}:{pohja}:{muoto}"] = s
        if otteet:
            # Arvotaan ensin muoto (jotta kahden äänen otteet eivät huku), sitten pohjasävel.
            muodot = sorted({k.rsplit(":", 1)[1] for k in otteet})
            muoto = taito.arvo([f"muoto:{m}" for m in muodot], rng).split(":")[1]
            ehdokkaat = [k for k in otteet if k.endswith(":" + muoto)]
            asia = taito.arvo(ehdokkaat, rng)
            return Tehtava("note", avain, laji, [Tapahtuma(0, 4, otteet[asia], asia)])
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


def _lataa_opittu() -> dict | None:
    """GiantMIDI-aineistosta lasketut siirtymätaulut (ks. docs/giantmidi.md)."""
    polku = Path(__file__).resolve().parent / "data" / "giantmidi.json"
    try:
        return json.loads(polku.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


OPITTU = _lataa_opittu()


def _askelpainot(taso: int, linja: str, edellinen: int | None) -> dict:
    """Seuraavan asteaskeleen todennäköisyydet: opittu taulu, tai varalla vanha sääntö."""
    if OPITTU:
        t = OPITTU["tasot"][taso][linja]
        rivi = t["alku"] if edellinen is None or abs(edellinen) > 8 else t["siirtyma"][edellinen + 8]
        return dict(zip(OPITTU["askeleet"], rivi))
    painot = {}
    for koko, p in ASKELPAINOT.items():
        for suunta in (1, -1):
            if edellinen is not None and abs(edellinen) >= 3 and (koko > 1 or suunta * edellinen > 0):
                continue
            painot[koko * suunta] = p
    return painot


def melodiatehtava(taito: Taito, asetukset: Asetukset, rng=random) -> Tehtava:
    """Lyhyt fraasi (2–4 tahtia), joka päättyy perussäveleen.

    Liike arvotaan oikeasta pianomusiikista opituilla todennäköisyyksillä: diskantissa melodian,
    bassoavaimessa bassolinjan (kvartit, kvintit ja oktaavit kuten oikealla vasemmalla kädellä).
    Taitomalli painottaa päälle heikkoja nuotteja ja heikkoja kuvioita.
    """
    avain = _valitse_avain(asetukset, rng)
    laji = _valitse_savellaji(taito, rng)
    alin, ylin = taito.alue(avain)
    savelet = teoria.savellajin_savelet(laji, alin, ylin)
    arvot = taito.nuottiarvot()
    tahdit = 2 if taito.tasot["rytmi"] == 0 else rng.choice([2, 2, 4])
    taso = taito.musiikkitaso(avain)
    linja = "mel" if avain == "treble" else "bas"

    kestot, rytmiasiat = [], []
    for t in range(tahdit):
        r = _tahdin_rytmi(arvot, rng, viimeinen=(t == tahdit - 1))
        kestot += r
        rytmiasiat.append("rytmi:" + "-".join(f"{x:g}" for x in r))

    # Aloitus perussoinnun sävelestä äänialan keskeltä, loppu perussäveleen.
    keski = (alin + ylin) // 2
    perus = teoria.perussavel_pc(laji)
    soinnun_pc = teoria.perussointu_pc(laji)
    nyky = min((n for n in savelet if n % 12 in soinnun_pc), key=lambda n: abs(n - keski))
    loppu = min((n for n in savelet if n % 12 == perus), key=lambda n: abs(n - keski))
    indeksi = {n: i for i, n in enumerate(savelet)}

    melodia, askeleet = [nyky], []
    for i in range(1, len(kestot)):
        if i == len(kestot) - 1:
            askeleet.append(indeksi[loppu] - indeksi[nyky])
            melodia.append(loppu)
            break
        jaljella = len(kestot) - 1 - i   # montako nuottia tämän jälkeen
        ehdokkaat, painot = [], []
        for askel, p in _askelpainot(taso, linja, askeleet[-1] if askeleet else None).items():
            j = indeksi[nyky] + askel
            # Pysytään äänialalla, ja loppusävel pitää ehtiä tavoittaa enintään terssin askelin.
            if p <= 0 or not 0 <= j < len(savelet) or abs(j - indeksi[loppu]) > 2 * jaljella:
                continue
            n = savelet[j]
            paino = p * taito.paino(f"nuotti:{avain}:{n}") ** 0.7
            if len(askeleet) >= 2:   # heikot kuviot useammin
                paino *= taito.paino("kuvio:" + teoria.kuvio((askeleet[-2], askeleet[-1], askel))) ** 0.5
            ehdokkaat.append(askel)
            painot.append(paino)
        askel = rng.choices(ehdokkaat, weights=painot, k=1)[0] if ehdokkaat else 0
        nyky = savelet[indeksi[nyky] + askel]
        melodia.append(nyky)
        askeleet.append(askel)

    tapahtumat, aika = [], 0.0
    for n, k in zip(melodia, kestot):
        tapahtumat.append(Tapahtuma(aika, k, (n,), f"nuotti:{avain}:{n}"))
        aika += k
    return Tehtava("melody", avain, laji, tapahtumat, tahdit, rytmiasiat, askeleet)
