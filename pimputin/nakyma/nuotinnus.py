"""Nuotinnuksen piirto pygamella Bravura-fontilla (SMuFL).

Mitat lasketaan viivavälistä S (pikseleinä). Bravuran merkit on suunniteltu niin, että fontin koko
4 * S vastaa viivastoa, ja merkin origo on sen paikalla viivastolla (esim. nuotinpään keskikohta).
"""
from dataclasses import dataclass
from pathlib import Path

import pygame
import pygame.freetype

from .. import teoria

FONTTI = Path(__file__).resolve().parent.parent / "fontit" / "Bravura.otf"

# SMuFL-merkit
G_AVAIN = "\uE050"
F_AVAIN = "\uE062"
AALTOSULKU = "\uE000"
TAHTILAJI_4 = "\uE084"
KOKONUOTTI = "\uE0A2"
PUOLINUOTTI = "\uE0A3"
MUSTA = "\uE0A4"
ALENNUS = "\uE260"
PALAUTUS = "\uE261"
YLENNYS = "\uE262"
LIPPU_YLOS = "\uE240"
LIPPU_ALAS = "\uE241"
PISTE = "\uE1E7"

ETUMERKKI = {"#": YLENNYS, "b": ALENNUS, "n": PALAUTUS}

# Sävellajin etumerkkien paikat diskanttiviivastolla (askel alimmasta viivasta).
YLENNYSPAIKAT = [8, 5, 9, 6, 3, 7, 4]
ALENNUSPAIKAT = [4, 7, 3, 6, 2, 5, 1]
BASSON_SIIRTO = -2   # bassoavaimessa samat merkit kaksi askelta alempana

MUSTE = (28, 28, 34)
HIMMEA = (150, 150, 160)
NYKYINEN = (35, 105, 220)
OIKEIN = (30, 150, 75)
VAARIN = (205, 55, 55)
MYOHASSA = (215, 140, 25)   # oikein vasta virheen jälkeen


@dataclass
class Nuottivari:
    """Mitä väriä kunkin tapahtuman nuotit saavat (indeksi -> väri)."""
    varit: dict
    oletus: tuple = MUSTE


class Nuotinnus:
    def __init__(self, viivavali: int = 14):
        pygame.freetype.init()
        self.S = viivavali
        self.fontti = pygame.freetype.Font(str(FONTTI), 4 * viivavali)
        self.fontti.origin = True
        self.fontti.pad = False

    # --- perusosat ------------------------------------------------------------------------------

    def merkki(self, pinta, x, y, merkki, vari=MUSTE):
        self.fontti.render_to(pinta, (round(x), round(y)), merkki, vari)

    def leveys(self, merkki) -> float:
        return self.fontti.get_rect(merkki).width

    def y(self, ala_y, askel) -> float:
        """Viivaston askeleen y-koordinaatti (0 = alin viiva, 8 = ylin)."""
        return ala_y - askel * self.S / 2

    def viivat(self, pinta, x0, x1, ala_y):
        paksuus = max(1, round(self.S * 0.1))
        for i in range(5):
            yy = round(ala_y - i * self.S)
            pygame.draw.line(pinta, MUSTE, (x0, yy), (x1, yy), paksuus)

    def alku(self, pinta, x, ala_y, avain, savellaji) -> float:
        """Avain, etumerkit ja tahtilaji. Palauttaa x:n, josta nuotit voivat alkaa."""
        S = self.S
        x += S * 0.6
        if avain == "treble":
            self.merkki(pinta, x, self.y(ala_y, 2), G_AVAIN)
            x += self.leveys(G_AVAIN) + S * 0.6
        else:
            self.merkki(pinta, x, self.y(ala_y, 6), F_AVAIN)
            x += self.leveys(F_AVAIN) + S * 0.6
        n = teoria.SAVELLAJIT[savellaji]
        siirto = 0 if avain == "treble" else BASSON_SIIRTO
        paikat = YLENNYSPAIKAT[:n] if n > 0 else ALENNUSPAIKAT[:-n]
        m = YLENNYS if n > 0 else ALENNUS
        for a in paikat:
            self.merkki(pinta, x, self.y(ala_y, a + siirto), m)
            x += self.leveys(m) + S * 0.15
        return x + S * 0.8

    def tahtilaji(self, pinta, x, ala_y) -> float:
        self.merkki(pinta, x, self.y(ala_y, 6), TAHTILAJI_4)
        self.merkki(pinta, x, self.y(ala_y, 2), TAHTILAJI_4)
        return x + self.leveys(TAHTILAJI_4) + self.S * 1.2

    def tahtiviiva(self, pinta, x, ala_y, loppu=False):
        S = self.S
        pygame.draw.line(pinta, MUSTE, (round(x), round(ala_y)), (round(x), round(ala_y - 4 * S)),
                         max(1, round(S * 0.12)))
        if loppu:
            pygame.draw.rect(pinta, MUSTE, (round(x + S * 0.35), round(ala_y - 4 * S), max(2, round(S * 0.4)),
                                            round(4 * S) + 1))

    # --- nuotit ---------------------------------------------------------------------------------

    def nuotti(self, pinta, x, ala_y, avain, savelet, savellaji, kesto=1.0, vari=MUSTE,
               varsi=True, suunta=None, varren_paa=None, lippu=True):
        """Yksi nuotti tai sointu (sama kesto) kohtaan x. Apuviivat, etumerkit, varsi, lippu, piste."""
        S = self.S
        paikat = [teoria.paikka(n, savellaji) for n in savelet]
        askeleet = [p.askel(avain) for p in paikat]
        pisteellinen = kesto in (1.5, 3.0)
        perus = kesto / 1.5 if pisteellinen else kesto
        paa = KOKONUOTTI if perus >= 4 else PUOLINUOTTI if perus >= 2 else MUSTA
        lev = self.leveys(paa)

        # Apuviivat
        apu = round(S * 1.0)
        for a in range(-2, min(askeleet) - 1, -2):
            yy = round(self.y(ala_y, a))
            pygame.draw.line(pinta, MUSTE, (x - apu * 0.35, yy), (x + lev + apu * 0.35, yy),
                             max(1, round(S * 0.12)))
        for a in range(10, max(askeleet) + 1, 2):
            yy = round(self.y(ala_y, a))
            pygame.draw.line(pinta, MUSTE, (x - apu * 0.35, yy), (x + lev + apu * 0.35, yy),
                             max(1, round(S * 0.12)))

        # Etumerkit vasemmalle, porrastetusti jos sointu
        for i, (p, a) in enumerate(sorted(zip(paikat, askeleet), key=lambda pa: -pa[1])):
            if p.etumerkki:
                m = ETUMERKKI[p.etumerkki]
                self.merkki(pinta, x - self.leveys(m) - S * (0.25 + 0.9 * (i % 2)), self.y(ala_y, a), m, vari)

        # Nuotinpäät; vierekkäiset (sekunti) siirretään sivuun
        edellinen = None
        for a in sorted(askeleet):
            dx = lev if edellinen is not None and a - edellinen == 1 else 0
            self.merkki(pinta, x + dx, self.y(ala_y, a), paa, vari)
            edellinen = a if dx == 0 else None
            if pisteellinen:
                pa = a if a % 2 else a + 1
                self.merkki(pinta, x + lev + S * 0.35, self.y(ala_y, pa), PISTE, vari)

        if perus >= 4 or not varsi:
            return None
        # Varsi: ylös, jos nuotit ovat keskiviivan alapuolella, muuten alas (palkitussa ryhmässä
        # suunnan ja varren pään päättää ryhmä).
        keski = (min(askeleet) + max(askeleet)) / 2
        ylos = keski < 4 if suunta is None else suunta
        pituus = 3.5 * S
        paks = max(1, round(S * 0.12))
        if ylos:
            vx = x + lev - paks / 2
            y0, y1 = self.y(ala_y, min(askeleet)) - S * 0.15, self.y(ala_y, max(askeleet)) - pituus
            y1 = min(y1, self.y(ala_y, 4)) if varren_paa is None else varren_paa
            pygame.draw.line(pinta, vari, (round(vx), round(y0)), (round(vx), round(y1)), paks)
            if perus <= 0.5 and lippu:
                self.merkki(pinta, vx - paks / 2, y1, LIPPU_YLOS, vari)
        else:
            vx = x + paks / 2
            y0, y1 = self.y(ala_y, max(askeleet)) + S * 0.15, self.y(ala_y, min(askeleet)) + pituus
            y1 = max(y1, self.y(ala_y, 4)) if varren_paa is None else varren_paa
            pygame.draw.line(pinta, vari, (round(vx), round(y0)), (round(vx), round(y1)), paks)
            if perus <= 0.5 and lippu:
                self.merkki(pinta, vx - paks / 2, y1, LIPPU_ALAS, vari)
        return vx, y1, ylos

    def palkkiryhma(self, pinta, xs, ala_y, avain, savelet_lista, savellaji, varit):
        """Kaksi (tai useampi) kahdeksasosaa yhteisellä palkilla."""
        S = self.S
        kaikki = [teoria.paikka(n, savellaji).askel(avain) for sv in savelet_lista for n in sv]
        ylos = (min(kaikki) + max(kaikki)) / 2 < 4
        if ylos:
            paa = min(self.y(ala_y, max(kaikki)) - 3.5 * S, self.y(ala_y, 4))
        else:
            paa = max(self.y(ala_y, min(kaikki)) + 3.5 * S, self.y(ala_y, 4))
        varret = []
        for x, sv, v in zip(xs, savelet_lista, varit):
            varret.append(self.nuotti(pinta, x, ala_y, avain, sv, savellaji, 0.5, v, suunta=ylos,
                                      varren_paa=paa, lippu=False))
        paksuus = S * 0.5
        vari = varit[0] if all(v == varit[0] for v in varit) else MUSTE
        x0, x1 = varret[0][0], varret[-1][0]
        dy = 0 if ylos else -paksuus
        pygame.draw.polygon(pinta, vari, [(x0, paa + dy), (x1, paa + dy), (x1, paa + dy + paksuus),
                                          (x0, paa + dy + paksuus)])


def kaksoisviivasto_y(rect: pygame.Rect, S: int, avaimet: tuple) -> dict:
    """Viivastojen alimpien viivojen y-koordinaatit: yksi viivasto keskellä tai molemmat."""
    keski = rect.centery
    if len(avaimet) == 2:
        vali = 7 * S
        return {"treble": keski - vali / 2 + 0 * S, "bass": keski + vali / 2 + 4 * S}
    return {avaimet[0]: keski + 2 * S}


def piirra_tehtava(pinta, rect, nuotinnus: Nuotinnus, tehtava, avaimet: tuple, varit: dict,
                   kursori: int | None = None, toistopaikka: float | None = None, haamut=(),
                   piilossa=frozenset()):
    """Piirtää tehtävän viivastolle. varit: tapahtuman indeksi -> väri.

    haamut: [(sävel, väri)] esim. väärin soitettu sävel näytetään himmeänä nuotinpäänä.
    toistopaikka: rytmitilan eteneminen iskuina (pystyviiva).
    """
    S = nuotinnus.S
    ala = kaksoisviivasto_y(rect, S, avaimet)
    x0, x1 = rect.left + S, rect.right - S
    for av, y in ala.items():
        nuotinnus.viivat(pinta, x0, x1, y)
    if len(avaimet) == 2:
        # Aaltosulku ja yhteinen alkuviiva
        ylin = ala["treble"] - 4 * S
        alin = ala["bass"]
        korkeus = alin - ylin
        sulku = pygame.freetype.Font(str(FONTTI), int(korkeus))
        sulku.origin = True
        sulku.render_to(pinta, (x0 - sulku.get_rect(AALTOSULKU).width - 3, alin), AALTOSULKU, MUSTE)
        pygame.draw.line(pinta, MUSTE, (x0, ylin), (x0, alin), max(1, round(S * 0.12)))
    alku = {av: nuotinnus.alku(pinta, x0, y, av, tehtava.savellaji) for av, y in ala.items()}
    nx = max(alku.values())
    if tehtava.tila == "melody":
        for av, y in ala.items():
            nuotinnus.tahtilaji(pinta, nx, y)
        nx = nuotinnus.tahtilaji(pygame.Surface((1, 1)), nx, 0)

    oma_y = ala[tehtava.avain]
    if tehtava.tila == "note":
        e = tehtava.tapahtumat[0]
        x = (nx + x1) / 2 - S
        nuotinnus.nuotti(pinta, x, oma_y, tehtava.avain, e.savelet, tehtava.savellaji, 1.0,
                         varit.get(0, MUSTE), varsi=False)
        for savel, vari, *_ in haamut:
            nuotinnus.nuotti(pinta, x + 4 * S, oma_y, tehtava.avain, (savel,), tehtava.savellaji, 1.0,
                             vari, varsi=False)
        return {}

    # Melodia: jokainen nuotti saa tilaa kestonsa mukaan, mutta lyhyetkin vähintään perusvälin
    # (kuten oikeassa nuotinnuksessa: kahdeksasosat eivät mene päällekkäin).
    leveys = x1 - nx - 2.5 * S
    def tila(kesto):
        return 1.0 + 0.9 * kesto
    tahdin_alku = {}
    kertyma, painot = 0.0, []
    for i, e in enumerate(tehtava.tapahtumat):
        tahti = int(e.alku // 4)
        if tahti not in tahdin_alku:
            tahdin_alku[tahti] = kertyma
            kertyma += 0.6          # pieni väli tahtiviivan jälkeen
        painot.append(kertyma)
        kertyma += tila(e.kesto)
    mittakaava = leveys / kertyma
    sijainnit = {i: nx + painot[i] * mittakaava for i in range(len(tehtava.tapahtumat))}
    tap = tehtava.tapahtumat
    i = 0
    while i < len(tap):
        e = tap[i]
        if i in piilossa:           # eteenpäin lukeminen: nuotti on jo peitetty
            i += 1
            continue
        # Kahdeksasosapari samalla iskulla -> yhteinen palkki
        if (e.kesto == 0.5 and e.alku % 1 == 0 and i + 1 < len(tap) and tap[i + 1].kesto == 0.5
                and i + 1 not in piilossa):
            nuotinnus.palkkiryhma(pinta, [sijainnit[i], sijainnit[i + 1]], oma_y, tehtava.avain,
                                  [e.savelet, tap[i + 1].savelet], tehtava.savellaji,
                                  [varit.get(i, MUSTE), varit.get(i + 1, MUSTE)])
            i += 2
            continue
        nuotinnus.nuotti(pinta, sijainnit[i], oma_y, tehtava.avain, e.savelet, tehtava.savellaji, e.kesto,
                         varit.get(i, MUSTE))
        i += 1
    for t in range(1, tehtava.tahdit + 1):
        bx = (nx + (tahdin_alku[t] - 0.45) * mittakaava) if t in tahdin_alku else x1 - S * 0.9
        for av, y in ala.items():
            nuotinnus.tahtiviiva(pinta, bx, y, loppu=t == tehtava.tahdit)
    # Rytmitilan toistopaikka: muunnetaan iskut x-koordinaatiksi tapahtumien välillä
    def iskusta_x(isku):
        for i, e in enumerate(tehtava.tapahtumat):
            if e.alku <= isku < e.alku + e.kesto:
                osuus = (isku - e.alku) / e.kesto
                return sijainnit[i] + osuus * tila(e.kesto) * mittakaava
        return x1 - S
    if kursori is not None and kursori in sijainnit:
        x = sijainnit[kursori] + nuotinnus.leveys(MUSTA) / 2
        pygame.draw.polygon(pinta, NYKYINEN, [(x - S * 0.5, oma_y + 2.2 * S), (x + S * 0.5, oma_y + 2.2 * S),
                                              (x, oma_y + 1.4 * S)])
    if toistopaikka is not None:
        x = iskusta_x(toistopaikka)
        ylin = min(ala.values()) - 5 * S
        pygame.draw.line(pinta, (*NYKYINEN,), (round(x), round(ylin)), (round(x), round(max(ala.values()) + S)), 2)
    for savel, vari, i in haamut:
        if i in sijainnit:
            nuotinnus.nuotti(pinta, sijainnit[i] + S * 1.3, oma_y, tehtava.avain, (savel,),
                             tehtava.savellaji, 1.0, vari, varsi=False)
    return sijainnit
