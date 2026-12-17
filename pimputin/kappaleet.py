"""Oikeat katkelmat: vapaiden pianokappaleiden alkuja harjoituksiksi ja palkinnoiksi.

Katkelmat on poimittu PDMX-aineistosta (docs/pdmx.md, tyokalut/pdmx/katkelmat.py). Jokainen on
kappaleen 8 tai 4 ensimmäistä tahtia molemmilla käsillä. Katkelma avautuu, kun sen sävellaji ja
nopeimmat nuottiarvot ovat taitomallin mukaan käytössä: oikea musiikki on palkinto harjoittelusta.
"""
import json
from dataclasses import dataclass
from pathlib import Path

from . import teoria
from .generaattori import Tapahtuma, Tehtava
from .taito import Taito

# Kestot, jotka nuotinnus osaa piirtää yhtenä nuottina.
PIIRRETTAVAT = {0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0, 4.0}
# Nopein nuottiarvo -> rytmitaso, jolla katkelma avautuu.
VAATIMUS = [(0.25, 6), (0.5, 2), (1.0, 1)]
# Näin monta helpointa katkelmaa on auki alusta asti, jotta Pieces-tilassa on aina soitettavaa.
AINA_AUKI = 3
# Yhdelle ruudulle mahtuva määrä soitettavia kohtia; tiheämmät katkelmat näytetään kaksi tahtia kerrallaan.
KOHTIA_RUUDULLA = 36


@dataclass
class Katkelma:
    tunnus: str
    nimi: str
    saveltaja: str
    lahde: str
    savellaji: str
    tahtilaji: tuple
    tahteja: int
    oikea: list           # [(alku, kesto, (nuottinimet))]
    vasen: list
    pisteet: float        # vaikeus aineistossa (pienempi = helpompi)
    rytmitaso: int        # millä rytmitasolla avautuu

    @property
    def otsikko(self) -> str:
        return f"{self.nimi}  ({self.saveltaja})" if self.saveltaja and self.saveltaja != "NA" else self.nimi

    @property
    def asia(self) -> str:
        return "kappale:" + self.tunnus


def _kelpaa(k: dict) -> bool:
    """Katkelma kelpaa, jos nuotinnus osaa piirtää sen: tuetut kestot, ei tahtiviivan ylityksiä,
    eikä samalla viivastolla päällekkäisiä ääniä (kaksi itsenäistä ääntä yhdessä kädessä)."""
    if k["kvintit"] not in teoria.KVINTIT_DUURI:
        return False
    tahti = teoria.tahdin_pituus(teoria.tahtilaji_tekstista(k["tahtilaji"]))
    for kasi in ("oikea", "vasen"):
        edellinen_loppu = 0.0
        for alku, kesto, savelet in k[kasi]:
            if kesto not in PIIRRETTAVAT or alku < edellinen_loppu - 1e-9:
                return False
            if alku % tahti + kesto > tahti + 1e-9:
                return False
            edellinen_loppu = alku + kesto
    return bool(k["oikea"]) and bool(k["vasen"])


def lataa(polku: Path | None = None) -> list:
    """Lukee katkelmat tiedostosta helpoimmasta vaikeimpaan. Puuttuva tiedosto -> tyhjä lista."""
    polku = polku or Path(__file__).resolve().parent / "data" / "pdmx_katkelmat.json"
    try:
        data = json.loads(polku.read_text(encoding="utf-8"))["katkelmat"]
    except (OSError, ValueError, KeyError):
        return []
    tulos = []
    for k in data:
        if not _kelpaa(k):
            continue
        nopein = min(kesto for kasi in ("oikea", "vasen") for _, kesto, _ in k[kasi])
        taso = next(t for raja, t in VAATIMUS if nopein <= raja) if nopein <= 1.0 else 0
        tunnus = (k.get("lahde") or k["nimi"]).rstrip("/").rsplit("/", 1)[-1]
        tulos.append(Katkelma(tunnus, k["nimi"].strip(), (k.get("saveltaja") or "").strip(), k.get("lahde", ""),
                              teoria.KVINTIT_DUURI[k["kvintit"]], teoria.tahtilaji_tekstista(k["tahtilaji"]),
                              k["tahteja"], [(a, d, tuple(s)) for a, d, s in k["oikea"]],
                              [(a, d, tuple(s)) for a, d, s in k["vasen"]], k.get("pisteet", 0.0), taso))
    tulos.sort(key=lambda k: (k.rytmitaso, k.pisteet))
    return tulos


def avoinna(katkelmat: list, taito: Taito) -> list:
    """Katkelmat, jotka nykyisillä taidoilla ovat auki."""
    etumerkinnat = {teoria.SAVELLAJIT[s] for s in taito.savellajit()}
    auki = [k for k in katkelmat
            if k.rytmitaso <= taito.tasot["rytmi"] and teoria.SAVELLAJIT[k.savellaji] in etumerkinnat]
    for k in katkelmat[:AINA_AUKI]:
        if k not in auki:
            auki.append(k)
    return auki


def _taukoja(alku: float, loppu: float, tahtilaji: tuple) -> list:
    """Täyttää hiljaisen välin tauoilla: (alku, kesto). Tauot eivät ylitä tahtiviivaa, ja kukin
    alkaa oman pituutensa monikerralta, kuten nuottikirjoituksessa."""
    tahti = teoria.tahdin_pituus(tahtilaji)
    arvot = [1.5, 0.5, 0.25] if teoria.iskun_pituus(tahtilaji) == 1.5 else [2.0, 1.0, 0.5, 0.25]
    tulos, kohta = [], alku
    while kohta < loppu - 1e-9:
        tahdissa = kohta % tahti
        tahdin_loppu = kohta - tahdissa + tahti
        if tahdissa < 1e-9 and loppu >= tahdin_loppu - 1e-9:
            tulos.append((kohta, tahti))            # koko tahdin tauko
            kohta = tahdin_loppu
            continue
        raja = min(loppu, tahdin_loppu)
        for a in arvot:
            if a <= raja - kohta + 1e-9 and abs(tahdissa / a - round(tahdissa / a)) < 1e-9:
                tulos.append((kohta, a))
                kohta += a
                break
        else:
            kohta = raja                              # ei pitäisi tapahtua; estetään ikuinen silmukka
    return tulos


def tehtavat(k: Katkelma, nuottiavaimet: tuple) -> list:
    """Muuttaa katkelman soitettaviksi tehtäviksi (ruutu kerrallaan).

    Soitetaan ne kädet, joiden nuottiavain on päällä: molemmat, vain oikea tai vain vasen.
    """
    kadet = [(av, osa) for av, osa in (("treble", k.oikea), ("bass", k.vasen)) if av in nuottiavaimet]
    tahti = teoria.tahdin_pituus(k.tahtilaji)
    kirjoitus = {}
    aanet = {}                                    # nuottiavain -> [(alku, kesto, (midi...))]
    for av, osa in kadet:
        aanet[av] = []
        for alku, kesto, nimet in osa:
            midit = []
            for nimi in nimet:
                midi, paikka = teoria.nimesta(nimi, k.savellaji)
                kirjoitus[midi] = paikka
                midit.append(midi)
            aanet[av].append((alku, kesto, tuple(sorted(midit))))
    # Ruudun koko: neljä tahtia, tiheissä katkelmissa kaksi.
    hetkia = len({a for osa in aanet.values() for a, _, _ in osa})
    ruutu = 4 if hetkia / k.tahteja * 4 <= KOHTIA_RUUDULLA else 2
    tulos = []
    for eka in range(0, k.tahteja, ruutu):
        t0, t1 = eka * tahti, min(k.tahteja, eka + ruutu) * tahti
        hetket = sorted({a for osa in aanet.values() for a, _, _ in osa if t0 <= a < t1})
        tapahtumat = []
        for j, hetki in enumerate(hetket):
            osat, asiat = [], []
            for av, osa in aanet.items():
                for alku, kesto, midit in osa:
                    if alku == hetki:
                        osat.append((av, midit, kesto))
                        asiat += [f"nuotti:{av}:{n}" for n in midit]
            seuraava = hetket[j + 1] if j + 1 < len(hetket) else t1
            savelet = tuple(sorted(n for _, s, _ in osat for n in s))
            tapahtumat.append(Tapahtuma(hetki - t0, seuraava - hetki, savelet, asiat[0], tuple(osat), tuple(asiat)))
        tauot = []
        for av, osa in aanet.items():
            kohta = t0
            for alku, kesto, _ in [x for x in osa if t0 <= x[0] < t1] + [(t1, 0, ())]:
                tauot += [(av, a - t0, d) for a, d in _taukoja(kohta, alku, k.tahtilaji)]
                kohta = alku + kesto
        if not tapahtumat:
            continue
        tulos.append(Tehtava("piece", kadet[0][0], k.savellaji, tapahtumat, int(round((t1 - t0) / tahti)), [], [],
                             k.tahtilaji, tauot, nimi=k.otsikko, kirjoitus=kirjoitus))
    return tulos
