"""Taitomalli: ohjelma oppii, mitkä asiat sujuvat ja mitkä eivät.

Jokaisesta "asiasta" (esim. nuotti G4 diskanttiavaimella, sointu Am, rytmilohko) pidetään kirjaa:
kuinka usein se menee oikein, kuinka nopeasti, ja kuinka hyvin se pysyy mielessä päivien yli.
Uusimmat yritykset painavat eniten (eksponentiaalinen liukuva keskiarvo), joten vanhat virheet
eivät kummittele ikuisesti.

Painotettu arvonta antaa heikoille, uusille ja unohtumassa oleville asioille enemmän painoa.
Kun alue on hallussa, avataan seuraava (apuviivat, laajempi ääniala, uusia sävellajeja, rytmejä).

Vaikeuden säätö toimii kahdella ikkunalla: pitkä (30 viimeisintä) ohjaa, kuinka paljon uutta
tarjotaan, ja lyhyt (6 viimeisintä) reagoi heti: virheputken jälkeen tulee varmoja asioita,
onnistumisputken jälkeen uutta. Ks. docs/motivaatio.md.
"""
import math
import random
import time
from dataclasses import dataclass, field, asdict

# Kuinka paljon uusin yritys painaa liukuvassa keskiarvossa (0..1).
ALFA = 0.3
# Reaktioaika, jota pidetään "sujuvana" (millisekunteina). Hitaampi = ei vielä opittu.
SUJUVA_MS = 1500
# Tavoiteltu onnistumisprosentti: tarpeeksi vaikeaa, ei turhauttavaa.
TAVOITE = 0.8
PAIVA = 86400.0
# Tallennetun taitomallin muoto: 2 = uudet rytmitasot (v0.3.0)
MALLI = 2

# Alueet nuottiavaimittain: (nimi, alin, ylin). Järjestyksessä helpoimmasta.
# Keski-C:n ympäristö on mukana alusta asti: GiantMIDI-aineistossa 16 % nuoteista on viivastojen
# välissä, ja PDMX:n helpoimmissa kappaleissa vasemman käden nuoteista 17 % on viivaston yläpuolella.
ALUEET = {
    "treble": [("Treble: middle C to F5", 60, 77), ("Treble: ledger lines", 57, 81), ("Treble: wide", 55, 86)],
    "bass": [("Bass: G2 to D4", 43, 62), ("Bass: ledger lines", 40, 65), ("Bass: wide", 36, 67)],
}
# Sävellajit avautuvat tässä järjestyksessä (aineiston helpoimpien kappaleiden yleisyysjärjestys:
# mollit duurien lomassa).
SAVELLAJIJARJESTYS = ["C", "G", "Am", "F", "Em", "D", "Dm", "Bb", "Gm", "A", "Eb", "Bm", "Cm", "E", "Ab"]
# Rytmitasojen nimet. Mitkä rytmilohkot kuuluvat millekin tasolle, on generaattorissa (LOHKOT).
# Järjestys tulee PDMX-aineiston yleisyyksistä: tauot ja iskun jälkeen alkava kahdeksasosa ovat
# yleisempiä kuin kuudestoistaosat (docs/pdmx.md).
RYTMITASOT = ["Whole & half notes", "Quarter notes", "Eighth notes", "Rests", "Off-beat eighths",
              "Dotted quarters", "Sixteenths", "Dotted eighths & mixed sixteenths"]
# Kahden käden yhteispelin vaiheet helpoimmasta: sama rytmi, vasen pitää, kaksi yhtä vastaan, vapaa.
KASITYYPIT = ["same", "hold", "2v1", "free"]
KASINIMET = {"same": "Same rhythm", "hold": "Left hand holds", "2v1": "Two against one", "free": "Independent hands"}


@dataclass
class Asia:
    """Yhden asian tilastot."""
    n: int = 0                 # yrityksiä yhteensä
    oikein: float = 0.5        # liukuva osumatarkkuus 0..1 (alkuarvaus puolivälissä)
    aika_ms: float = 3000.0    # liukuva reaktioaika
    viimeksi: int = 0          # monennellako tehtävällä nähtiin viimeksi
    aika: float = 0.0          # milloin nähtiin viimeksi (kellonaika sekunteina, 0 = ei tietoa)
    kesto_pv: float = 0.3      # kestävyys: montako päivää asia pysyy mielessä (kasvaa kertauksesta)
    paras_ms: float = 0.0      # oma ennätys: nopein oikea vastaus (0 = ei vielä)

    def paivita(self, onnistui: bool, aika_ms: float | None, kierros: int, nyt: float) -> bool:
        """Kirjaa yrityksen. Palauttaa True, jos syntyi selvä oma ennätys."""
        self.n += 1
        a = ALFA if self.n > 1 else 0.6   # ensimmäinen yritys painaa enemmän alkuarvausta vastaan
        self.oikein += a * ((1.0 if onnistui else 0.0) - self.oikein)
        # Kestävyys: jos asia muistui tauon jälkeen, se pysyy jatkossa pidempään. Heti perään
        # toistettu kasvattaa vain vähän, ja virhe puolittaa (Ankin ajatus).
        tauko_pv = (nyt - self.aika) / PAIVA if self.aika else 0.0
        if onnistui:
            self.kesto_pv += 1.2 * max(0.02, min(tauko_pv, 60.0))
        else:
            self.kesto_pv = max(0.2, self.kesto_pv * 0.5)
        ennatys = False
        if aika_ms is not None and onnistui:
            self.aika_ms += a * (aika_ms - self.aika_ms)
            # Alle 150 ms ei ole lukemista vaan arvaus tai soinnun toinen ääni: ei kelpaa ennätykseksi.
            if aika_ms >= 150 and (self.paras_ms == 0 or aika_ms < self.paras_ms):
                # Ennätyksestä ilmoitetaan vasta, kun asiaa on harjoiteltu ja parannus on selvä.
                ennatys = self.n >= 6 and self.paras_ms > 0 and aika_ms < self.paras_ms * 0.92
                self.paras_ms = aika_ms
        self.viimeksi = kierros
        self.aika = nyt
        return ennatys

    def muistissa(self, nyt: float) -> float:
        """Arvio 0..1 siitä, kuinka hyvin asia on vielä mielessä (unohtamiskäyrä)."""
        if not self.aika:
            return 1.0
        return math.exp(-max(0.0, nyt - self.aika) / PAIVA / self.kesto_pv)

    def hallussa(self) -> bool:
        return self.n >= 3 and self.oikein >= 0.85 and self.aika_ms <= SUJUVA_MS * 1.3


@dataclass
class Taito:
    asiat: dict = field(default_factory=dict)
    kierros: int = 0
    tasot: dict = field(default_factory=lambda: {"treble": 0, "bass": 0, "savellaji": 0, "rytmi": 0, "kadet": 0})
    viimeiset: list = field(default_factory=list)   # viimeisimmät tulokset (True/False), max 30
    # Soiton analyysi
    virhetyypit: dict = field(default_factory=dict)   # tyyppi -> määrä
    sekaannukset: dict = field(default_factory=dict)  # "avain:tavoite:soitettu" -> määrä
    ajoitus: list = field(default_factory=list)       # rytmitilan ajoitusvirheet (ms, +myöhässä), max 300
    sointuhajonta: list = field(default_factory=list) # soinnun äänten ero (ms), max 100
    lammittely: int = 0    # montako seuraavaa tehtävää on lämmittelyä (hallittua aineistoa); ei tallenneta

    # --- kirjanpito ---------------------------------------------------------------------------

    def asia(self, avain: str) -> Asia:
        if avain not in self.asiat:
            self.asiat[avain] = Asia()
        return self.asiat[avain]

    def kirjaa(self, avain: str, onnistui: bool, aika_ms: float | None = None, nyt: float | None = None,
               laske: bool = True) -> bool:
        """Kirjaa yhden yrityksen tuloksen. Palauttaa True, jos syntyi oma ennätys.

        laske=False: tulos ei vaikuta vaikeuden säätöön (käytetään, kun samasta soitetusta nuotista
        kirjataan useita asioita, esim. nuotti, sävellaji ja lukutilanne).
        """
        ennatys = self.asia(avain).paivita(onnistui, aika_ms, self.kierros, time.time() if nyt is None else nyt)
        if laske:
            self.viimeiset = (self.viimeiset + [onnistui])[-30:]
        return ennatys

    def kirjaa_virhe(self, avain: str, tavoite: int, soitettu: int, tyyppi: str):
        self.virhetyypit[tyyppi] = self.virhetyypit.get(tyyppi, 0) + 1
        k = f"{avain}:{tavoite}:{soitettu}"
        self.sekaannukset[k] = self.sekaannukset.get(k, 0) + 1

    def kirjaa_ajoitus(self, virheet_ms: list):
        self.ajoitus = (self.ajoitus + [round(v) for v in virheet_ms])[-300:]

    def kirjaa_hajonta(self, ms: float):
        self.sointuhajonta = (self.sointuhajonta + [round(ms)])[-100:]

    def musiikkitaso(self, avain: str) -> int:
        """Generaattorin taso 0..4: mitä pidemmällä ollaan, sitä vaikeampaa liikettä."""
        return min(4, self.tasot[avain] + self.tasot["rytmi"] // 3 + self.tasot["savellaji"] // 4)

    def uusi_kierros(self):
        self.kierros += 1
        self.lammittely = max(0, self.lammittely - 1)

    def onnistumisprosentti(self) -> float:
        if not self.viimeiset:
            return TAVOITE
        return sum(self.viimeiset) / len(self.viimeiset)

    # --- vaikeuden säätö ------------------------------------------------------------------------

    def tunnelma(self) -> str:
        """Lyhyt ikkuna: 'varma' = juuri nyt menee huonosti, tarjotaan hallittua aineistoa;
        'uutta' = pitkä onnistumisputki, tarjotaan uutta; muuten 'normaali'.

        Helpotus tehdään hiljaa: tasoja ei pudoteta eikä käyttäjälle ilmoiteta mitään.
        """
        v = self.viimeiset
        if self.lammittely > 0:
            return "varma"
        if (len(v) >= 3 and not any(v[-3:])) or (len(v) >= 6 and sum(v[-6:]) <= 2):
            return "varma"
        if len(v) >= 8 and all(v[-8:]):
            return "uutta"
        return "normaali"

    def paino(self, avain: str, nyt: float | None = None) -> float:
        """Mitä heikompi, hitaampi tai unohtumassa, sitä suurempi paino."""
        a = self.asiat.get(avain)
        tunnelma = self.tunnelma()
        # Kun menee liian hyvin, uudet asiat saavat enemmän painoa; kun menee huonosti, vähemmän.
        haaste = max(0.4, min(1.6, 1.0 + (self.onnistumisprosentti() - TAVOITE) * 3))
        if a is None or a.n == 0:
            return 1.2 * haaste * {"varma": 0.1, "uutta": 2.0}.get(tunnelma, 1.0)
        if tunnelma == "varma":
            return 0.05 + a.oikein ** 3            # vain sitä, mikä varmasti onnistuu
        heikkous = 1.0 - a.oikein
        hitaus = max(0.0, min(1.0, (a.aika_ms - SUJUVA_MS) / 3000)) * 0.6
        tauko = min(0.3, (self.kierros - a.viimeksi) / 100)          # opitutkin palaavat välillä
        unohdus = 0.8 * (1.0 - a.muistissa(time.time() if nyt is None else nyt))   # päivien tauko
        return 0.12 + heikkous * 1.5 + hitaus + tauko + unohdus

    def arvo(self, avaimet: list, rng: random.Random = random, kertoimet: dict | None = None):
        """Arpoo yhden avaimen painotetusti. kertoimet: avain -> lisäkerroin (esim. yleisyys)."""
        painot = [self.paino(k) * (kertoimet or {}).get(k, 1.0) for k in avaimet]
        return rng.choices(avaimet, weights=painot, k=1)[0]

    # --- tasot -----------------------------------------------------------------------------------

    def alue(self, avain: str) -> tuple:
        """Nykyinen ääniala (alin, ylin) nuottiavaimelle."""
        _, alin, ylin = ALUEET[avain][self.tasot[avain]]
        return alin, ylin

    def savellajit(self) -> list:
        return SAVELLAJIJARJESTYS[: self.tasot["savellaji"] + 1]

    def tahtilajit(self) -> list:
        """Käytössä olevat tahtilajit: 3/4 ja 2/4 neljäsosien myötä, 6/8 kahdeksasosien myötä."""
        tulos = ["4/4"]
        if self.tasot["rytmi"] >= 1:
            tulos += ["3/4", "2/4"]
        if self.tasot["rytmi"] >= 2:
            tulos.append("6/8")
        return tulos

    def kasityypit(self) -> list:
        return KASITYYPIT[: self.tasot["kadet"] + 1]

    def nuottiasiat(self, nuottiavaimet: list) -> list:
        """Kaikki tällä hetkellä avoinna olevat nuottiasiat (edistymislaskuria varten)."""
        from . import teoria
        avaimet = set()
        for av in nuottiavaimet:
            alin, ylin = self.alue(av)
            for k in self.savellajit():
                avaimet.update(f"nuotti:{av}:{n}" for n in teoria.savellajin_savelet(k, alin, ylin))
        return sorted(avaimet)

    def hallussa(self, avaimet: list) -> int:
        return sum(1 for k in avaimet if k in self.asiat and self.asiat[k].hallussa())

    def tarkista_tasot(self, nuottiavaimet: list, rytmiasiat: list = ()) -> list:
        """Avaa seuraavan alueen, jos nykyinen on hallussa. Palauttaa ilmoitukset avatuista.

        rytmiasiat: nykyisen rytmitason lohkojen avaimet (generaattori tietää ne).
        """
        from . import teoria
        ilmoitukset = []
        for av in nuottiavaimet:
            if self.tasot[av] + 1 >= len(ALUEET[av]):
                continue
            alin, ylin = self.alue(av)
            avaimet = [f"nuotti:{av}:{n}" for k in self.savellajit()
                       for n in teoria.savellajin_savelet(k, alin, ylin)]
            if _alue_hallussa(self, avaimet):
                self.tasot[av] += 1
                ilmoitukset.append(f"New range unlocked: {ALUEET[av][self.tasot[av]][0]}")
        # Sävellaji: kun nykyisen sävellajin nuotit sujuvat kaikilla käytössä olevilla avaimilla.
        if self.tasot["savellaji"] + 1 < len(SAVELLAJIJARJESTYS):
            uusin = self.savellajit()[-1]
            avaimet = []
            for av in nuottiavaimet:
                alin, ylin = self.alue(av)
                avaimet += [f"nuotti:{av}:{n}" for n in teoria.savellajin_savelet(uusin, alin, ylin)]
            if avaimet and _alue_hallussa(self, avaimet) and self.tasot["treble"] + self.tasot["bass"] >= 1:
                self.tasot["savellaji"] += 1
                ilmoitukset.append(f"New key unlocked: {teoria.savellajin_nimi(self.savellajit()[-1])}")
        # Rytmi: kun nykyisen tason lohkot sujuvat.
        if self.tasot["rytmi"] + 1 < len(RYTMITASOT) and rytmiasiat:
            if _alue_hallussa(self, list(rytmiasiat), vaadi_aika=False):
                self.tasot["rytmi"] += 1
                ilmoitukset.append(f"New rhythms unlocked: {RYTMITASOT[self.tasot['rytmi']]}")
        # Kädet yhdessä: kun nykyinen vaihe sujuu.
        if self.tasot["kadet"] + 1 < len(KASITYYPIT):
            a = self.asiat.get("kadet:" + KASITYYPIT[self.tasot["kadet"]])
            if a and a.n >= 5 and a.oikein >= 0.8:
                self.tasot["kadet"] += 1
                ilmoitukset.append(f"Hands together: {KASINIMET[KASITYYPIT[self.tasot['kadet']]]} unlocked")
        return ilmoitukset

    def heikoimmat(self, maara: int = 8, etuliite: str = "") -> list:
        """Heikoimmat asiat (vähintään kerran yritetyt) heikoimmasta alkaen."""
        nahdyt = [(k, a) for k, a in self.asiat.items() if a.n > 0 and k.startswith(etuliite)]
        nahdyt.sort(key=lambda ka: (ka[1].oikein, -ka[1].aika_ms))
        return nahdyt[:maara]

    # --- tallennus -------------------------------------------------------------------------------

    def sanakirjaksi(self) -> dict:
        return {
            "malli": MALLI,
            "asiat": {k: asdict(a) for k, a in self.asiat.items()},
            "kierros": self.kierros,
            "tasot": dict(self.tasot),
            "viimeiset": list(self.viimeiset),
            "virhetyypit": dict(self.virhetyypit),
            "sekaannukset": dict(self.sekaannukset),
            "ajoitus": list(self.ajoitus),
            "sointuhajonta": list(self.sointuhajonta),
        }

    @classmethod
    def sanakirjasta(cls, d: dict) -> "Taito":
        t = cls()
        t.asiat = {k: Asia(**a) for k, a in d.get("asiat", {}).items()}
        t.kierros = d.get("kierros", 0)
        t.tasot.update(d.get("tasot", {}))
        t.viimeiset = list(d.get("viimeiset", []))
        t.virhetyypit = dict(d.get("virhetyypit", {}))
        t.sekaannukset = dict(d.get("sekaannukset", {}))
        t.ajoitus = list(d.get("ajoitus", []))
        t.sointuhajonta = list(d.get("sointuhajonta", []))
        t.tasot["savellaji"] = min(t.tasot["savellaji"], len(SAVELLAJIJARJESTYS) - 1)
        if d and d.get("malli", 1) < 2:
            # v0.2.0:n rytmitasot olivat 0..3 (kokonuotit, neljäsosat, kahdeksasosat, pisteelliset).
            # Kolme ensimmäistä ovat ennallaan; pisteelliset ovat nyt taso 5. Vanhat rytmiasiat
            # ("rytmi:1-1-0.5-0.5") olivat kokonaisia tahteja, uudet ovat lohkoja: vanhat pois.
            t.tasot["rytmi"] = {3: 5}.get(t.tasot["rytmi"], t.tasot["rytmi"])
            t.asiat = {k: a for k, a in t.asiat.items() if not k.startswith("rytmi:")}
        t.tasot["rytmi"] = min(t.tasot["rytmi"], len(RYTMITASOT) - 1)
        return t


def _alue_hallussa(t: Taito, avaimet: list, vaadi_aika: bool = True) -> bool:
    """Alue on hallussa, kun lähes kaikki sen asiat on nähty ja ne sujuvat."""
    if not avaimet:
        return False
    asiat = [t.asiat.get(k) for k in avaimet]
    nahdyt = [a for a in asiat if a and a.n >= 3]
    if len(nahdyt) < 0.8 * len(avaimet):
        return False
    keski = sum(a.oikein for a in nahdyt) / len(nahdyt)
    # Keskiarvon lisäksi yksikään asia ei saa olla selvästi heikko.
    if keski < 0.85 or min(a.oikein for a in nahdyt) < 0.65:
        return False
    if vaadi_aika:
        ajat = sorted(a.aika_ms for a in nahdyt)
        if ajat[len(ajat) // 2] > 2000:
            return False
    return True
