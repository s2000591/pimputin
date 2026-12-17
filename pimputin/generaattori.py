"""Harjoitusten generointi taitomallin mukaan.

Melodian liike arvotaan oikeasta pianomusiikista opituilla todennäköisyyksillä (PDMX, varalla
GiantMIDI), ja rytmi kootaan rytmilohkoista, joiden yleisyys ja järjestys tulevat PDMX-aineistosta
(docs/pdmx.md). Taitomallin painot ohjaavat, mitä nuotteja, kuvioita ja rytmejä harjoituksiin tulee.

Kaikki ajat ja kestot ovat neljäsosina: neljäsosa = 1.0, kahdeksasosa = 0.5, 6/8-tahti = 3.0.
"""
import json
import random
from dataclasses import dataclass, field
from pathlib import Path

from . import teoria
from .taito import Taito


@dataclass
class Tapahtuma:
    """Yksi soitettava kohta: alkuhetki ja kesto neljäsosina, sekä soitettavat sävelet.

    Kahden käden tehtävässä samaan aikaan alkavat nuotit ovat yksi kohta: savelet sisältää
    molempien käsien sävelet, ja osat kertoo, mitkä niistä piirretään millekin viivastolle.
    """
    alku: float
    kesto: float
    savelet: tuple
    asia: str            # taitomallin avain, johon tulos kirjataan
    osat: tuple = ()     # ((nuottiavain, sävelet, kesto), ...); tyhjä = kaikki tehtävän omalle viivastolle
    asiat: tuple = ()    # kaikki kirjattavat asiat, jos niitä on useita (kaksi kättä)


@dataclass
class Tehtava:
    tila: str            # "note", "melody" tai "piece"
    avain: str           # "treble" tai "bass" (kahden käden tehtävässä "treble")
    savellaji: str
    tapahtumat: list = field(default_factory=list)
    tahdit: int = 1
    rytmiasiat: list = field(default_factory=list)   # (asia, [tapahtumien indeksit], alku, pituus) lohkoittain
    askeleet: list = field(default_factory=list)     # melodian asteaskeleet (kuvioiden tunnistukseen)
    tahtilaji: tuple = (4, 4)
    tauot: list = field(default_factory=list)        # (nuottiavain, alku, kesto)
    kadet: str = ""                                  # kahden käden tehtävän tyyppi ("same", "hold", ...)
    nimi: str = ""                                   # oikean katkelman nimi ja säveltäjä
    kirjoitus: dict = field(default_factory=dict)    # MIDI-sävel -> Paikka (katkelman oma kirjoitusasu)

    @property
    def tahdin_pituus(self) -> float:
        return teoria.tahdin_pituus(self.tahtilaji)

    @property
    def iskuja(self) -> float:
        """Koko tehtävän pituus neljäsosina."""
        return self.tahdit * self.tahdin_pituus

    def osat(self, e: Tapahtuma) -> tuple:
        return e.osat or ((self.avain, e.savelet, e.kesto),)


@dataclass
class Asetukset:
    nuottiavaimet: tuple = ("treble",)   # ("treble",), ("bass",) tai molemmat
    soinnut: bool = False
    tempo: int = 72
    ennakko: int = 0     # eteenpäin lukeminen: montako nuottia soittokohdasta eteenpäin on piilossa
    tahtilaji: str = "auto"              # "auto" tai esim. "3/4"
    kadet: bool = False                  # kädet yhdessä (vaatii molemmat nuottiavaimet)
    autotempo: bool = True               # rytmitilan tempo säätyy onnistumisen mukaan


# --- rytmilohkot ----------------------------------------------------------------------------------

@dataclass(frozen=True)
class Lohko:
    """Rytmin rakennuspalikka: yksi tai useampi isku, jotka kuuluvat yhteen.

    nimi on sekä taitomallin avain ("rytmi:" + nimi) että käyttäjälle näkyvä nimi.
    osat: ((kesto neljäsosina, soiko), ...); soiko = False on tauko.
    yleisyys: suhteellinen yleisyys PDMX-aineistossa (painottaa arvontaa).
    """
    nimi: str
    osat: tuple
    taso: int
    yleisyys: float

    @property
    def pituus(self) -> float:
        return sum(k for k, _ in self.osat)

    @property
    def tauko(self) -> bool:
        return not any(soi for _, soi in self.osat)

    @property
    def asia(self) -> str:
        return "rytmi:" + self.nimi


N, T = True, False
# Tahtilajit, joissa isku on neljäsosa (2/4, 3/4, 4/4).
LOHKOT_NELJ = [
    Lohko("whole note", ((4.0, N),), 0, 0.10),
    Lohko("half note", ((2.0, N),), 0, 0.22),
    Lohko("quarter note", ((1.0, N),), 1, 0.40),
    Lohko("dotted half note", ((3.0, N),), 1, 0.06),
    Lohko("two eighths", ((0.5, N), (0.5, N)), 2, 0.20),
    Lohko("quarter rest", ((1.0, T),), 3, 0.08),
    Lohko("half rest", ((2.0, T),), 3, 0.03),
    Lohko("eighth rest + eighth", ((0.5, T), (0.5, N)), 4, 0.06),
    Lohko("dotted quarter + eighth", ((1.5, N), (0.5, N)), 5, 0.06),
    Lohko("four sixteenths", ((0.25, N),) * 4, 6, 0.05),
    Lohko("dotted eighth + sixteenth", ((0.75, N), (0.25, N)), 7, 0.034),
    Lohko("eighth + two sixteenths", ((0.5, N), (0.25, N), (0.25, N)), 7, 0.013),
    Lohko("two sixteenths + eighth", ((0.25, N), (0.25, N), (0.5, N)), 7, 0.006),
]
# Kolmijakoiset (6/8): isku on pisteellinen neljäsosa.
LOHKOT_KOLMI = [
    Lohko("dotted quarter (6/8)", ((1.5, N),), 2, 0.19),
    Lohko("dotted half (6/8)", ((3.0, N),), 2, 0.05),
    Lohko("three eighths (6/8)", ((0.5, N),) * 3, 2, 0.26),
    Lohko("quarter + eighth (6/8)", ((1.0, N), (0.5, N)), 2, 0.17),
    Lohko("dotted quarter rest (6/8)", ((1.5, T),), 3, 0.07),
    Lohko("eighth + quarter (6/8)", ((0.5, N), (1.0, N)), 5, 0.015),
    Lohko("six sixteenths (6/8)", ((0.25, N),) * 6, 6, 0.05),
]
LOHKOT = {b.nimi: b for b in LOHKOT_NELJ + LOHKOT_KOLMI}
# Tahtilajien yleisyys PDMX:ssä (painottaa automaattista valintaa).
TAHTILAJIEN_YLEISYYS = {"4/4": 0.56, "3/4": 0.20, "6/8": 0.08, "2/4": 0.06}


def lohkot(tahtilaji: tuple, taso: int) -> list:
    """Tahtilajiin sopivat lohkot annetulle rytmitasolle asti."""
    kaikki = LOHKOT_KOLMI if teoria.iskun_pituus(tahtilaji) == 1.5 else LOHKOT_NELJ
    return [b for b in kaikki if b.taso <= taso and b.pituus <= teoria.tahdin_pituus(tahtilaji)]


def tason_rytmiasiat(taso: int) -> list:
    """Rytmitason omat lohkot taitomallin avaimina (tason avaamista varten)."""
    return [b.asia for b in LOHKOT_NELJ if b.taso == taso]


def _saa_alkaa(b: Lohko, kohta: float, tahtilaji: tuple) -> bool:
    """Pitkät lohkot alkavat vain tahdin vahvoilta kohdilta, jotta isku pysyy luettavana."""
    isku = teoria.iskun_pituus(tahtilaji)
    iskuja = b.pituus / isku
    if iskuja <= 1:
        return True
    if tahtilaji == (4, 4):
        return kohta == 0 if iskuja >= 3 else kohta in (0.0, 2.0)
    return kohta == 0 or (tahtilaji == (3, 4) and iskuja == 2 and kohta <= 1)


def _loppunuotti(tahtilaji: tuple, sallitut: list, rng) -> Lohko:
    """Fraasin viimeinen, pitkä nuotti."""
    if teoria.iskun_pituus(tahtilaji) == 1.5:
        return LOHKOT[rng.choice(["dotted quarter (6/8)", "dotted quarter (6/8)", "dotted half (6/8)"])]
    if tahtilaji == (3, 4):
        return LOHKOT["dotted half note"]
    if tahtilaji == (4, 4) and LOHKOT["whole note"] in sallitut and rng.random() < 0.3:
        return LOHKOT["whole note"]
    return LOHKOT["half note"]


def tahdin_lohkot(taito: Taito, tahtilaji: tuple, sallitut: list, rng, viimeinen: bool = False,
                  eka: bool = False) -> list:
    """Täyttää yhden tahdin lohkoilla. Yleiset ja heikosti sujuvat lohkot tulevat useammin."""
    pituus = teoria.tahdin_pituus(tahtilaji)
    isku = teoria.iskun_pituus(tahtilaji)
    loppu = _loppunuotti(tahtilaji, sallitut, rng) if viimeinen else None
    raja = pituus - (loppu.pituus if loppu else 0)
    kohta, tulos = 0.0, []
    while kohta < raja - 1e-9:
        sopivat = [b for b in sallitut
                   if b.pituus <= raja - kohta + 1e-9 and _saa_alkaa(b, kohta, tahtilaji)
                   # Tauko ei aloita fraasia, eikä taukoja tule kahta peräkkäin tai kahta samaan tahtiin.
                   and not (b.tauko and ((eka and not tulos) or any(x.tauko for x in tulos)))
                   and not (not b.osat[0][1] and eka and not tulos)]
        if not sopivat:
            sopivat = [LOHKOT["dotted quarter (6/8)" if isku == 1.5 else "quarter note"]]
        painot = [b.yleisyys * taito.paino(b.asia) ** 0.8 for b in sopivat]
        b = rng.choices(sopivat, weights=painot, k=1)[0]
        tulos.append(b)
        kohta += b.pituus
    if loppu:
        tulos.append(loppu)
    return tulos


def rytmi(taito: Taito, tahtilaji: tuple, tahdit: int, sallitut: list, rng) -> list:
    """Koko fraasin rytmi: lista (alku, kesto, soiko, lohko)."""
    tulos = []
    pituus = teoria.tahdin_pituus(tahtilaji)
    for t in range(tahdit):
        kohta = t * pituus
        for b in tahdin_lohkot(taito, tahtilaji, sallitut, rng, viimeinen=(t == tahdit - 1), eka=(t == 0)):
            for kesto, soi in b.osat:
                tulos.append((kohta, kesto, soi, b))
                kohta += kesto
    return tulos


# --- valinnat -------------------------------------------------------------------------------------

def _valitse_avain(asetukset: Asetukset, rng) -> str:
    return rng.choice(list(asetukset.nuottiavaimet))


def _valitse_savellaji(taito: Taito, rng) -> str:
    lajit = taito.savellajit()
    if len(lajit) == 1:
        return lajit[0]
    return teoria_avain(taito.arvo([f"savellaji:{k}" for k in lajit], rng))


def _valitse_tahtilaji(taito: Taito, asetukset: Asetukset, rng) -> tuple:
    if asetukset.tahtilaji != "auto":
        return teoria.tahtilaji_tekstista(asetukset.tahtilaji)
    lajit = taito.tahtilajit()
    asia = taito.arvo([f"tahtilaji:{t}" for t in lajit], rng,
                      {f"tahtilaji:{t}": TAHTILAJIEN_YLEISYYS[t] for t in lajit})
    return teoria.tahtilaji_tekstista(teoria_avain(asia))


def teoria_avain(asia: str) -> str:
    return asia.split(":", 1)[1]


def _sallitut_lohkot(taito: Taito, tahtilaji: tuple, laji: str) -> list:
    """Rytmilohkot tälle tehtävälle. Yksi uusi asia kerrallaan: kun sävellaji on vasta avattu,
    rytmi pidetään kaksi tasoa helpompana (docs/motivaatio.md)."""
    taso = taito.tasot["rytmi"]
    if len(taito.savellajit()) > 1 and taito.asia(f"savellaji:{laji}").n < 12:
        taso = max(1, taso - 2)
    # Käsin valittu tahtilaji voi vaatia lohkoja, joita taso ei vielä sisällä (3/4 tarvitsee
    # neljäsosat, 6/8 kahdeksasosat).
    if teoria.iskun_pituus(tahtilaji) == 1.5:
        taso = max(taso, 2)
    elif tahtilaji != (4, 4):
        taso = max(taso, 1)
    return lohkot(tahtilaji, taso)


def _tahtimaara(taito: Taito, tahtilaji: tuple, rng) -> int:
    """Fraasin pituus säätyy portaattomasti: kun menee hyvin, pidempiä; kun huonosti, lyhyitä."""
    if taito.tasot["rytmi"] == 0 or taito.tunnelma() == "varma":
        return 2
    if tahtilaji == (2, 4):
        return 4
    return 4 if rng.random() < max(0.15, min(0.85, (taito.onnistumisprosentti() - 0.6) * 2.5)) else 2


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
            # Vasemmalla kädellä oktaavi on selvästi yleisin ote (PDMX: 11 % iskuista), joten se
            # saa bassoavaimella lisäpainoa.
            muodot = sorted({k.rsplit(":", 1)[1] for k in otteet})
            kertoimet = {"muoto:8": 2.5} if avain == "bass" else None
            muoto = taito.arvo([f"muoto:{m}" for m in muodot], rng, kertoimet).split(":")[1]
            ehdokkaat = [k for k in otteet if k.endswith(":" + muoto)]
            asia = taito.arvo(ehdokkaat, rng)
            return Tehtava("note", avain, laji, [Tapahtuma(0, 4, otteet[asia], asia)])
    savelet = {f"nuotti:{avain}:{n}": n for n in teoria.savellajin_savelet(laji, alin, ylin)}
    asia = taito.arvo(list(savelet), rng)
    return Tehtava("note", avain, laji, [Tapahtuma(0, 4, (savelet[asia],), asia)])


# --- melodian liike -------------------------------------------------------------------------------

# Askelkokojen todennäköisyydet melodiassa (asteina), jos opittuja tauluja ei löydy.
ASKELPAINOT = {1: 0.55, 2: 0.25, 3: 0.12, 4: 0.08}


def _lataa_opittu() -> dict | None:
    """Siirtymätaulut: ensisijaisesti PDMX (nuotinnetut kappaleet, docs/pdmx.md), varalla GiantMIDI."""
    kansio = Path(__file__).resolve().parent / "data"
    for nimi in ("pdmx.json", "giantmidi.json"):
        try:
            d = json.loads((kansio / nimi).read_text(encoding="utf-8"))
            return {"lahde": d["lahde"], "askeleet": d["askeleet"], "tasot": d["tasot"]}
        except (OSError, ValueError, KeyError):
            continue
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


def linja(taito: Taito, avain: str, laji: str, maara: int, rng, kerroin=None) -> tuple:
    """Arpoo sävelkulun: maara nuottia, alku perussoinnun sävelestä ja loppu perussäveleen.

    Diskantissa käytetään melodian liikettä, bassoavaimessa bassolinjan (kvartit, kvintit ja
    oktaavit kuten oikealla vasemmalla kädellä). Taitomalli painottaa heikkoja nuotteja ja kuvioita.
    kerroin(i, sävel) -> lisäpaino nuotille i (kahden käden tehtävissä: sopiiko toiseen käteen).
    Palauttaa (sävelet, asteaskeleet).
    """
    alin, ylin = taito.alue(avain)
    savelet = teoria.savellajin_savelet(laji, alin, ylin)
    taso = taito.musiikkitaso(avain)
    tyyppi = "mel" if avain == "treble" else "bas"
    keski = (alin + ylin) // 2
    perus = teoria.perussavel_pc(laji)
    soinnun_pc = teoria.perussointu_pc(laji)
    loppu = min((n for n in savelet if n % 12 == perus), key=lambda n: abs(n - keski))
    indeksi = {n: i for i, n in enumerate(savelet)}
    if maara == 1:
        return [loppu], []
    # Alku perussoinnun sävelestä läheltä äänialan keskikohtaa, mutta niin läheltä loppusäveltä,
    # että sinne ehditään enintään terssin askelin (lyhyissä fraaseissa tämä rajaa).
    nyky = min((n for n in savelet if n % 12 in soinnun_pc and abs(indeksi[n] - indeksi[loppu]) <= 2 * (maara - 1)),
               key=lambda n: abs(n - keski))

    melodia, askeleet = [nyky], []
    for i in range(1, maara):
        if i == maara - 1:
            askeleet.append(indeksi[loppu] - indeksi[nyky])
            melodia.append(loppu)
            break
        jaljella = maara - 1 - i   # montako nuottia tämän jälkeen
        ehdokkaat, painot = [], []
        for askel, p in _askelpainot(taso, tyyppi, askeleet[-1] if askeleet else None).items():
            j = indeksi[nyky] + askel
            # Pysytään äänialalla, ja loppusävel pitää ehtiä tavoittaa enintään terssin askelin.
            if p <= 0 or not 0 <= j < len(savelet) or abs(j - indeksi[loppu]) > 2 * jaljella:
                continue
            n = savelet[j]
            paino = p * taito.paino(f"nuotti:{avain}:{n}") ** 0.7
            if len(askeleet) >= 2:   # heikot kuviot useammin
                paino *= taito.paino("kuvio:" + teoria.kuvio((askeleet[-2], askeleet[-1], askel))) ** 0.5
            if kerroin:
                paino *= kerroin(i, n)
            ehdokkaat.append(askel)
            painot.append(paino)
        askel = rng.choices(ehdokkaat, weights=painot, k=1)[0] if ehdokkaat else 0
        nyky = savelet[indeksi[nyky] + askel]
        melodia.append(nyky)
        askeleet.append(askel)
    return melodia, askeleet


def _rytmiasiat(r: list, indeksit: dict) -> list:
    """Ryhmittelee rytmin lohkoittain: (asia, [tapahtumien indeksit], alku, pituus).

    indeksit: alkuhetki -> tapahtuman indeksi. Taukolohkolla ei ole indeksejä.
    """
    tulos, edellinen = [], None
    for alku, _, soi, b in r:
        if edellinen is None or b is not edellinen[0] or alku >= edellinen[1]:
            tulos.append((b.asia, [], alku, b.pituus))
            edellinen = (b, alku + b.pituus - 1e-9)
        if soi and alku in indeksit:
            tulos[-1][1].append(indeksit[alku])
    return tulos


def melodiatehtava(taito: Taito, asetukset: Asetukset, rng=random) -> Tehtava:
    """Lyhyt fraasi (2–4 tahtia), joka päättyy perussäveleen. Kädet yhdessä -asetuksella
    tehdään kahden käden tehtävä."""
    if asetukset.kadet and len(asetukset.nuottiavaimet) == 2:
        return kasitehtava(taito, asetukset, rng)
    avain = _valitse_avain(asetukset, rng)
    laji = _valitse_savellaji(taito, rng)
    tahtilaji = _valitse_tahtilaji(taito, asetukset, rng)
    tahdit = _tahtimaara(taito, tahtilaji, rng)
    r = rytmi(taito, tahtilaji, tahdit, _sallitut_lohkot(taito, tahtilaji, laji), rng)
    soivat = [(alku, kesto) for alku, kesto, soi, _ in r if soi]
    melodia, askeleet = linja(taito, avain, laji, len(soivat), rng)
    tapahtumat = [Tapahtuma(alku, kesto, (n,), f"nuotti:{avain}:{n}") for (alku, kesto), n in zip(soivat, melodia)]
    tauot = [(avain, alku, kesto) for alku, kesto, soi, _ in r if not soi]
    indeksit = {e.alku: i for i, e in enumerate(tapahtumat)}
    return Tehtava("melody", avain, laji, tapahtumat, tahdit, _rytmiasiat(r, indeksit), askeleet,
                   tahtilaji, tauot)


# --- kädet yhdessä --------------------------------------------------------------------------------

# Sävelluokkien erot, jotka soivat hyvin yhdessä (priimi, terssit, kvintti, sekstit).
KONSONANSSIT = {0, 3, 4, 7, 8, 9}


def kasitehtava(taito: Taito, asetukset: Asetukset, rng=random) -> Tehtava:
    """Kahden käden tehtävä: oikea käsi diskanttiviivastolla, vasen bassoviivastolla.

    Vaiheet tulevat PDMX-aineistosta (docs/pdmx.md): helpoissa kappaleissa kädet soittavat
    useimmiten samaa rytmiä tai toinen pitää pitkää ääntä; käsien eri rytmit ovat se, mikä
    erottaa vaikeat kappaleet helpoista.
      same: sama rytmi molemmilla      hold: vasen pitää pitkää ääntä
      2v1:  kaksi nuottia yhtä vastaan  free: molemmilla oma rytmi
    """
    laji = _valitse_savellaji(taito, rng)
    tahtilaji = _valitse_tahtilaji(taito, asetukset, rng)
    tahdit = 2 if taito.tunnelma() == "varma" or taito.tasot["kadet"] == 0 else _tahtimaara(taito, tahtilaji, rng)
    tyyppi = teoria_avain(taito.arvo([f"kadet:{t}" for t in taito.kasityypit()], rng))
    sallitut = _sallitut_lohkot(taito, tahtilaji, laji)
    isku = teoria.iskun_pituus(tahtilaji)
    pituus = teoria.tahdin_pituus(tahtilaji)
    yksi_per_isku = [b for b in sallitut if b.pituus == isku and not b.tauko and b.osat[0][1]] or sallitut

    def tasaiset():
        """Yksi nuotti joka iskulle, viimeisessä tahdissa pitkä loppunuotti."""
        tulos = []
        for t in range(tahdit):
            kohta = t * pituus
            loppu = _loppunuotti(tahtilaji, sallitut, rng).pituus if t == tahdit - 1 else 0
            while kohta < (t + 1) * pituus - loppu - 1e-9:
                tulos.append((kohta, isku))
                kohta += isku
            if loppu:
                tulos.append((kohta, loppu))
        return tulos

    oikea_r = rytmi(taito, tahtilaji, tahdit, yksi_per_isku if tyyppi == "2v1" else sallitut, rng)
    oikea = [(a, k) for a, k, soi, _ in oikea_r if soi]
    oikea_tauot = [(a, k) for a, k, soi, _ in oikea_r if not soi]
    vasen_tauot = []
    if tyyppi == "same":
        vasen, vasen_tauot = list(oikea), list(oikea_tauot)
    elif tyyppi == "hold":
        # Yksi koko tahdin ääni; 4/4:ssa joskus kaksi puolinuottia.
        vasen = []
        for t in range(tahdit):
            if tahtilaji == (4, 4) and rng.random() < 0.4:
                vasen += [(t * pituus, 2.0), (t * pituus + 2.0, 2.0)]
            else:
                vasen.append((t * pituus, pituus))
    elif tyyppi == "2v1":
        vasen = tasaiset()
        if rng.random() < 0.3:            # välillä toisin päin: vasen liikkuu, oikea soittaa iskut
            vasen, oikea = oikea, vasen
            vasen_tauot, oikea_tauot = oikea_tauot, []
    else:
        vasen_r = rytmi(taito, tahtilaji, tahdit, sallitut, rng)
        vasen = [(a, k) for a, k, soi, _ in vasen_r if soi]
        vasen_tauot = [(a, k) for a, k, soi, _ in vasen_r if not soi]

    melodia, _ = linja(taito, "treble", laji, len(oikea), rng)

    def soiva_oikea(hetki):
        """Oikean käden sävel, joka soi annetulla hetkellä (tai None)."""
        for (a, k), n in zip(oikea, melodia):
            if a <= hetki < a + k:
                return n
        return None

    def sopii(i, n):
        m = soiva_oikea(vasen[i][0])
        return 1.0 if m is None else (4.0 if (m - n) % 12 in KONSONANSSIT else 0.25)

    basso, _ = linja(taito, "bass", laji, len(vasen), rng, sopii)

    # Yhdistetään kohdiksi: samaan aikaan alkavat nuotit ovat yksi soitettava kohta.
    oik = {a: (n, k) for (a, k), n in zip(oikea, melodia)}
    vas = {a: (n, k) for (a, k), n in zip(vasen, basso)}
    hetket = sorted(set(oik) | set(vas))
    tapahtumat = []
    for j, hetki in enumerate(hetket):
        osat, asiat = [], []
        if hetki in oik:
            osat.append(("treble", (oik[hetki][0],), oik[hetki][1]))
            asiat.append(f"nuotti:treble:{oik[hetki][0]}")
        if hetki in vas:
            osat.append(("bass", (vas[hetki][0],), vas[hetki][1]))
            asiat.append(f"nuotti:bass:{vas[hetki][0]}")
        seuraava = hetket[j + 1] if j + 1 < len(hetket) else tahdit * pituus
        savelet = tuple(sorted(n for _, s, _ in osat for n in s))
        tapahtumat.append(Tapahtuma(hetki, seuraava - hetki, savelet, asiat[0], tuple(osat), tuple(asiat)))
    tauot = [("treble", a, k) for a, k in oikea_tauot] + [("bass", a, k) for a, k in vasen_tauot]
    indeksit = {e.alku: i for i, e in enumerate(tapahtumat)}
    return Tehtava("melody", "treble", laji, tapahtumat, tahdit, _rytmiasiat(oikea_r, indeksit), [],
                   tahtilaji, tauot, kadet=tyyppi)
