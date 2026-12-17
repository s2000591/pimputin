"""Päiväkirja: harjoittelukerrat (sessiot), viikkotavoite ja session yhteenveto.

Taitomalli (taito.py) kertoo, mitä osataan nyt. Päiväkirja kertoo, milloin on harjoiteltu ja
miten kerta meni, jotta edistyminen voidaan näyttää: viikon harjoituspäivät, viimeisten päivien
aktiivisuus ja kerran lopuksi yksi konkreettinen parannus. Ei tiedä mitään pygamesta.
"""
import time
from dataclasses import dataclass, field

# Jos edellisestä tehtävästä on tätä pidempi tauko, alkaa uusi harjoittelukerta.
TAUKO_S = 30 * 60
# Päivä lasketaan harjoituspäiväksi, kun tehtäviä on kertynyt vähintään näin monta.
PAIVAN_MINIMI = 10
# Viikkotavoite: monenako päivänä viikossa. Anteeksiantavampi kuin katkeamaton päiväputki.
VIIKKOTAVOITE = 4
# Yhden harjoittelukerran tavoitepituus: lyhyt kerta, jolla on selvä loppu.
KERRAN_TAVOITE_S = 5 * 60


def paiva(nyt: float) -> str:
    """Paikallinen päivämäärä muodossa 2026-12-17."""
    return time.strftime("%Y-%m-%d", time.localtime(nyt))


@dataclass
class Paivakirja:
    sessiot: list = field(default_factory=list)   # [{"pvm", "alku", "loppu", "tehtavia", "oikein", "kohtia", "tilat"}]

    def kirjaa_tehtava(self, nyt: float, tila: str, oikein: int, kohtia: int) -> dict:
        """Kirjaa yhden valmiin tehtävän nykyiseen kertaan (tai aloittaa uuden). Palauttaa kerran."""
        s = self.sessiot[-1] if self.sessiot else None
        if s is None or nyt - s["loppu"] > TAUKO_S or s["pvm"] != paiva(nyt):
            s = {"pvm": paiva(nyt), "alku": nyt, "loppu": nyt, "tehtavia": 0, "oikein": 0, "kohtia": 0, "tilat": {}}
            self.sessiot.append(s)
            self.sessiot = self.sessiot[-600:]
        s["loppu"] = nyt
        s["tehtavia"] += 1
        s["oikein"] += oikein
        s["kohtia"] += kohtia
        s["tilat"][tila] = s["tilat"].get(tila, 0) + 1
        return s

    def paivat(self) -> dict:
        """Päivämäärä -> tehtävien määrä."""
        tulos = {}
        for s in self.sessiot:
            tulos[s["pvm"]] = tulos.get(s["pvm"], 0) + s["tehtavia"]
        return tulos

    def viikon_paivat(self, nyt: float) -> list:
        """Kuluvan viikon päivät maanantaista sunnuntaihin: True, jos sinä päivänä harjoiteltiin."""
        paivat = self.paivat()
        viikonpaiva = time.localtime(nyt).tm_wday      # maanantai = 0
        return [paivat.get(paiva(nyt + (i - viikonpaiva) * 86400), 0) >= PAIVAN_MINIMI for i in range(7)]

    def viime_paivat(self, nyt: float, maara: int = 14) -> list:
        """Viimeisten päivien tehtävämäärät vanhimmasta uusimpaan (tilastojen pylväät)."""
        paivat = self.paivat()
        return [paivat.get(paiva(nyt - (maara - 1 - i) * 86400), 0) for i in range(maara)]

    def harjoituspaivia(self) -> int:
        return sum(1 for n in self.paivat().values() if n >= PAIVAN_MINIMI)

    def kesto_s(self) -> float:
        """Nykyisen kerran kesto sekunteina."""
        return self.sessiot[-1]["loppu"] - self.sessiot[-1]["alku"] if self.sessiot else 0.0


def paras_parannus(alussa: dict, taito, vahintaan: int = 3):
    """Etsii kerran selvimmän parannuksen: asia, jonka reaktioaika lyheni eniten kerran aikana.

    alussa: asia -> (n, oikein, aika_ms) kerran alussa. Palauttaa (asia, ennen_ms, nyt_ms) tai None.
    """
    paras = None
    for k, a in taito.asiat.items():
        if k not in alussa or not k.startswith(("nuotti:", "sointu:")):
            continue
        n0, _, aika0 = alussa[k]
        if a.n - n0 < vahintaan or n0 < 1:
            continue
        ero = aika0 - a.aika_ms
        if ero > 150 and (paras is None or ero > paras[1] - paras[2]):
            paras = (k, aika0, a.aika_ms)
    return paras
