"""Taitomalli: ohjelma oppii, mitkä asiat sujuvat ja mitkä eivät.

Jokaisesta "asiasta" (esim. nuotti G4 diskanttiavaimella, sointu Am, rytmisolu) pidetään kirjaa:
kuinka usein se menee oikein ja kuinka nopeasti. Uusimmat yritykset painavat eniten
(eksponentiaalinen liukuva keskiarvo), joten vanhat virheet eivät kummittele ikuisesti.

Painotettu arvonta antaa heikoille ja uusille asioille enemmän painoa, opituille vähemmän.
Kun alue on hallussa, avataan seuraava (apuviivat, laajempi ääniala, uusia sävellajeja, rytmejä).
"""
import random
from dataclasses import dataclass, field, asdict

# Kuinka paljon uusin yritys painaa liukuvassa keskiarvossa (0..1).
ALFA = 0.3
# Reaktioaika, jota pidetään "sujuvana" (millisekunteina). Hitaampi = ei vielä opittu.
SUJUVA_MS = 1500
# Tavoiteltu onnistumisprosentti: tarpeeksi vaikeaa, ei turhauttavaa.
TAVOITE = 0.8

# Alueet nuottiavaimittain: (nimi, alin, ylin). Järjestyksessä helpoimmasta.
# Keski-C:n ympäristö on mukana alusta asti: GiantMIDI-aineistossa 16 % nuoteista on viivastojen välissä.
ALUEET = {
    "treble": [("Treble: middle C to F5", 60, 77), ("Treble: ledger lines", 57, 81), ("Treble: wide", 55, 86)],
    "bass": [("Bass: G2 to middle C", 43, 60), ("Bass: ledger lines", 40, 64), ("Bass: wide", 36, 65)],
}
# Sävellajit avautuvat tässä järjestyksessä (aineiston helpoimpien kappaleiden yleisyysjärjestys:
# mollit duurien lomassa).
SAVELLAJIJARJESTYS = ["C", "G", "Am", "F", "Em", "D", "Dm", "Bb", "Gm", "A", "Eb", "Bm", "Cm"]
# Rytmitasot: mitkä nuottiarvot (iskuina 4/4-tahdissa) ovat käytössä.
RYTMITASOT = [
    ("Whole & half notes", [4.0, 2.0]),
    ("Quarter notes", [4.0, 2.0, 1.0]),
    ("Eighth notes", [2.0, 1.0, 0.5]),
    ("Dotted notes", [2.0, 1.5, 1.0, 0.5]),
]


@dataclass
class Asia:
    """Yhden asian tilastot."""
    n: int = 0                 # yrityksiä yhteensä
    oikein: float = 0.5        # liukuva osumatarkkuus 0..1 (alkuarvaus puolivälissä)
    aika_ms: float = 3000.0    # liukuva reaktioaika
    viimeksi: int = 0          # monennellako tehtävällä nähtiin viimeksi

    def paivita(self, onnistui: bool, aika_ms: float | None, kierros: int):
        self.n += 1
        a = ALFA if self.n > 1 else 0.6   # ensimmäinen yritys painaa enemmän alkuarvausta vastaan
        self.oikein += a * ((1.0 if onnistui else 0.0) - self.oikein)
        if aika_ms is not None and onnistui:
            self.aika_ms += a * (aika_ms - self.aika_ms)
        self.viimeksi = kierros

    def hallussa(self) -> bool:
        return self.n >= 3 and self.oikein >= 0.85 and self.aika_ms <= SUJUVA_MS * 1.3


@dataclass
class Taito:
    asiat: dict = field(default_factory=dict)
    kierros: int = 0
    tasot: dict = field(default_factory=lambda: {"treble": 0, "bass": 0, "savellaji": 0, "rytmi": 0})
    viimeiset: list = field(default_factory=list)   # viimeisimmät tulokset (True/False), max 30
    # Soiton analyysi
    virhetyypit: dict = field(default_factory=dict)   # tyyppi -> määrä
    sekaannukset: dict = field(default_factory=dict)  # "avain:tavoite:soitettu" -> määrä
    ajoitus: list = field(default_factory=list)       # rytmitilan ajoitusvirheet (ms, +myöhässä), max 300
    sointuhajonta: list = field(default_factory=list) # soinnun äänten ero (ms), max 100

    # --- kirjanpito ---------------------------------------------------------------------------

    def asia(self, avain: str) -> Asia:
        if avain not in self.asiat:
            self.asiat[avain] = Asia()
        return self.asiat[avain]

    def kirjaa(self, avain: str, onnistui: bool, aika_ms: float | None = None):
        """Kirjaa yhden yrityksen tuloksen."""
        self.asia(avain).paivita(onnistui, aika_ms, self.kierros)
        self.viimeiset = (self.viimeiset + [onnistui])[-30:]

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
        return min(4, self.tasot[avain] + self.tasot["rytmi"] // 2 + self.tasot["savellaji"] // 4)

    def uusi_kierros(self):
        self.kierros += 1

    def onnistumisprosentti(self) -> float:
        if not self.viimeiset:
            return TAVOITE
        return sum(self.viimeiset) / len(self.viimeiset)

    # --- painot ja arvonta ---------------------------------------------------------------------

    def paino(self, avain: str) -> float:
        """Mitä heikompi, hitaampi tai pidempään näkemättä, sitä suurempi paino."""
        a = self.asiat.get(avain)
        # Kun menee liian hyvin, uudet asiat saavat enemmän painoa; kun menee huonosti, vähemmän.
        haaste = max(0.4, min(1.6, 1.0 + (self.onnistumisprosentti() - TAVOITE) * 3))
        if a is None or a.n == 0:
            return 1.2 * haaste
        heikkous = 1.0 - a.oikein
        hitaus = max(0.0, min(1.0, (a.aika_ms - SUJUVA_MS) / 3000)) * 0.6
        tauko = min(0.5, (self.kierros - a.viimeksi) / 60)   # opitutkin palaavat välillä
        return 0.12 + heikkous * 1.5 + hitaus + tauko

    def arvo(self, avaimet: list, rng: random.Random = random):
        """Arpoo yhden avaimen painotetusti."""
        painot = [self.paino(k) for k in avaimet]
        return rng.choices(avaimet, weights=painot, k=1)[0]

    # --- tasot -----------------------------------------------------------------------------------

    def alue(self, avain: str) -> tuple:
        """Nykyinen ääniala (alin, ylin) nuottiavaimelle."""
        _, alin, ylin = ALUEET[avain][self.tasot[avain]]
        return alin, ylin

    def savellajit(self) -> list:
        return SAVELLAJIJARJESTYS[: self.tasot["savellaji"] + 1]

    def nuottiarvot(self) -> list:
        return RYTMITASOT[self.tasot["rytmi"]][1]

    def tarkista_tasot(self, nuottiavaimet: list) -> list:
        """Avaa seuraavan alueen, jos nykyinen on hallussa. Palauttaa ilmoitukset avatuista."""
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
        # Rytmi: kun rytmisolut sujuvat.
        if self.tasot["rytmi"] + 1 < len(RYTMITASOT):
            avaimet = [k for k in self.asiat if k.startswith("rytmi:")]
            if len(avaimet) >= 3 and _alue_hallussa(self, avaimet, vaadi_aika=False):
                self.tasot["rytmi"] += 1
                ilmoitukset.append(f"New rhythms unlocked: {RYTMITASOT[self.tasot['rytmi']][0]}")
        return ilmoitukset

    def heikoimmat(self, maara: int = 8, etuliite: str = "") -> list:
        """Heikoimmat asiat (vähintään kerran yritetyt) heikoimmasta alkaen."""
        nahdyt = [(k, a) for k, a in self.asiat.items() if a.n > 0 and k.startswith(etuliite)]
        nahdyt.sort(key=lambda ka: (ka[1].oikein, -ka[1].aika_ms))
        return nahdyt[:maara]

    # --- tallennus -------------------------------------------------------------------------------

    def sanakirjaksi(self) -> dict:
        return {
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
