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
TAHTILAJI_0 = 0xE080          # tahtilajin numerot 0..9 ovat peräkkäin tästä alkaen
KOKONUOTTI = "\uE0A2"
PUOLINUOTTI = "\uE0A3"
MUSTA = "\uE0A4"
ALENNUS = "\uE260"
PALAUTUS = "\uE261"
YLENNYS = "\uE262"
LIPPU_YLOS = "\uE240"
LIPPU_ALAS = "\uE241"
LIPPU16_YLOS = "\uE242"
LIPPU16_ALAS = "\uE243"
TAUOT = {4.0: "\uE4E3", 2.0: "\uE4E4", 1.0: "\uE4E5", 0.5: "\uE4E6", 0.25: "\uE4E7"}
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
# Sävellajin värit (valinnainen): nuotit, joita etumerkintä ylentää tai alentaa.
YLENNETTY = (190, 45, 135)
ALENNETTU = (95, 75, 205)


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
        self.savellajivarit = False   # väritetäänkö sävellajin ylentämät ja alentamat nuotit

    def savellajivari(self, p, savellaji):
        """Väri nuotille, jota sävellajin etumerkintä muuttaa (eikä nuotilla ole omaa etumerkkiä)."""
        if not self.savellajivarit or p.etumerkki is not None:
            return None
        muutos = teoria.etumerkit(savellaji)[teoria.KIRJAIMET[p.diatoninen % 7]]
        return YLENNETTY if muutos > 0 else ALENNETTU if muutos < 0 else None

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
        vari = MUSTE if not self.savellajivarit else (YLENNETTY if n > 0 else ALENNETTU)
        for a in paikat:
            self.merkki(pinta, x, self.y(ala_y, a + siirto), m, vari)
            x += self.leveys(m) + S * 0.15
        return x + S * 0.8

    def tahtilaji(self, pinta, x, ala_y, tahtilaji=(4, 4)) -> float:
        """Tahtilajin numerot päällekkäin. Palauttaa x:n, josta nuotit voivat alkaa."""
        yla = "".join(chr(TAHTILAJI_0 + int(c)) for c in str(tahtilaji[0]))
        ala = "".join(chr(TAHTILAJI_0 + int(c)) for c in str(tahtilaji[1]))
        lev = max(self.leveys(yla), self.leveys(ala))
        self.merkki(pinta, x + (lev - self.leveys(yla)) / 2, self.y(ala_y, 6), yla)
        self.merkki(pinta, x + (lev - self.leveys(ala)) / 2, self.y(ala_y, 2), ala)
        return x + lev + self.S * 1.2

    def tahtiviiva(self, pinta, x, ala_y, loppu=False):
        S = self.S
        pygame.draw.line(pinta, MUSTE, (round(x), round(ala_y)), (round(x), round(ala_y - 4 * S)),
                         max(1, round(S * 0.12)))
        if loppu:
            pygame.draw.rect(pinta, MUSTE, (round(x + S * 0.35), round(ala_y - 4 * S), max(2, round(S * 0.4)),
                                            round(4 * S) + 1))

    def tauko(self, pinta, x, ala_y, kesto, vari=MUSTE):
        """Tauko kohtaan x. Pisteelliset tauot (6/8:n pisteellinen neljäsosa) saavat pisteen."""
        pisteellinen = kesto in (1.5, 0.75, 3.0)
        perus = kesto / 1.5 if pisteellinen else kesto
        m = TAUOT.get(perus, TAUOT[1.0])
        # Kokotauko roikkuu neljännestä viivasta, muut asettuvat keskiviivalle.
        self.merkki(pinta, x, self.y(ala_y, 6 if perus >= 4 else 4), m, vari)
        if pisteellinen:
            self.merkki(pinta, x + self.leveys(m) + self.S * 0.3, self.y(ala_y, 5), PISTE, vari)

    # --- nuotit ---------------------------------------------------------------------------------

    def paikat(self, savelet, savellaji, kirjoitus=None) -> list:
        """Nuottien paikat viivastolla. kirjoitus: valmiiksi kirjoitetun kappaleen oma kirjoitusasu."""
        return [(kirjoitus or {}).get(n) or teoria.paikka(n, savellaji) for n in savelet]

    def nuotti(self, pinta, x, ala_y, avain, savelet, savellaji, kesto=1.0, vari=MUSTE,
               varsi=True, suunta=None, varren_paa=None, lippu=True, kirjoitus=None):
        """Yksi nuotti tai sointu (sama kesto) kohtaan x. Apuviivat, etumerkit, varsi, lippu, piste."""
        S = self.S
        paikat = self.paikat(savelet, savellaji, kirjoitus)
        askeleet = [p.askel(avain) for p in paikat]
        pisteellinen = kesto in (0.75, 1.5, 3.0)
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

        # Nuotinpäät; vierekkäiset (sekunti) siirretään sivuun. Vielä soittamaton (musta) nuotti
        # voi saada sävellajin värin; yksittäisellä nuotilla myös varsi saa saman värin.
        paiden_varit = {a: (self.savellajivari(p, savellaji) if vari == MUSTE else None) or vari
                        for p, a in zip(paikat, askeleet)}
        if len(askeleet) == 1:
            vari = paiden_varit[askeleet[0]]
        edellinen = None
        for a in sorted(askeleet):
            dx = lev if edellinen is not None and a - edellinen == 1 else 0
            self.merkki(pinta, x + dx, self.y(ala_y, a), paa, paiden_varit[a])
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
        lippu_ylos = {0.5: LIPPU_YLOS, 0.25: LIPPU16_YLOS}.get(perus)
        lippu_alas = {0.5: LIPPU_ALAS, 0.25: LIPPU16_ALAS}.get(perus)
        if ylos:
            vx = x + lev - paks / 2
            y0, y1 = self.y(ala_y, min(askeleet)) - S * 0.15, self.y(ala_y, max(askeleet)) - pituus
            y1 = min(y1, self.y(ala_y, 4)) if varren_paa is None else varren_paa
            pygame.draw.line(pinta, vari, (round(vx), round(y0)), (round(vx), round(y1)), paks)
            if lippu_ylos and lippu:
                self.merkki(pinta, vx - paks / 2, y1, lippu_ylos, vari)
        else:
            vx = x + paks / 2
            y0, y1 = self.y(ala_y, max(askeleet)) + S * 0.15, self.y(ala_y, min(askeleet)) + pituus
            y1 = max(y1, self.y(ala_y, 4)) if varren_paa is None else varren_paa
            pygame.draw.line(pinta, vari, (round(vx), round(y0)), (round(vx), round(y1)), paks)
            if lippu_alas and lippu:
                self.merkki(pinta, vx - paks / 2, y1, lippu_alas, vari)
        return vx, y1, ylos

    def palkkiryhma(self, pinta, xs, ala_y, avain, savelet_lista, savellaji, varit, kestot=None,
                    kirjoitus=None):
        """Samaan iskuun kuuluvat kahdeksas- ja kuudestoistaosat yhteisellä palkilla.

        Kahdeksasosilla on yksi palkki. Kuudestoistaosat saavat toisen palkin naapurinsa kanssa,
        tai lyhyen tyngän, jos naapuri on pidempi (pisteellinen kahdeksasosa + kuudestoistaosa).
        """
        S = self.S
        kestot = kestot or [0.5] * len(xs)
        kaikki = [p.askel(avain) for sv in savelet_lista for p in self.paikat(sv, savellaji, kirjoitus)]
        ylos = (min(kaikki) + max(kaikki)) / 2 < 4
        if ylos:
            paa = min(self.y(ala_y, max(kaikki)) - 3.5 * S, self.y(ala_y, 4))
        else:
            paa = max(self.y(ala_y, min(kaikki)) + 3.5 * S, self.y(ala_y, 4))
        varret = []
        for x, sv, v, k in zip(xs, savelet_lista, varit, kestot):
            varret.append(self.nuotti(pinta, x, ala_y, avain, sv, savellaji, k, v, suunta=ylos,
                                      varren_paa=paa, lippu=False, kirjoitus=kirjoitus))
        paksuus = S * 0.5
        vari = varit[0] if all(v == varit[0] for v in varit) else MUSTE
        vx = [v[0] for v in varret]

        def palkki(x0, x1, taso):
            # taso 0 = varren päässä, taso 1 = toinen palkki sen sisäpuolella
            y = paa + taso * S * 0.75 if ylos else paa - paksuus - taso * S * 0.75
            pygame.draw.polygon(pinta, vari, [(x0, y), (x1, y), (x1, y + paksuus), (x0, y + paksuus)])

        palkki(vx[0], vx[-1], 0)
        for i, k in enumerate(kestot):
            if k != 0.25:
                continue
            if i + 1 < len(kestot) and kestot[i + 1] == 0.25:
                palkki(vx[i], vx[i + 1], 1)
            elif not (i > 0 and kestot[i - 1] == 0.25):
                # Yksinäinen kuudestoistaosa: tynkä naapurin suuntaan.
                palkki(vx[i] - S * 1.1, vx[i], 1) if i > 0 else palkki(vx[i], vx[i] + S * 1.1, 1)


def kaksoisviivasto_y(rect: pygame.Rect, S: int, avaimet: tuple) -> dict:
    """Viivastojen alimpien viivojen y-koordinaatit: yksi viivasto keskellä tai molemmat."""
    keski = rect.centery
    if len(avaimet) == 2:
        vali = 7 * S
        return {"treble": keski - vali / 2 + 0 * S, "bass": keski + vali / 2 + 4 * S}
    return {avaimet[0]: keski + 2 * S}


def _vali(kesto: float) -> float:
    """Kuinka paljon vaakatilaa annetun pituinen aikaväli saa. Lyhyetkin nuotit saavat perusvälin,
    kuten oikeassa nuotinnuksessa: kuudestoistaosat eivät mene päällekkäin."""
    return 1.0 + 0.9 * kesto


def piirra_tehtava(pinta, rect, nuotinnus: Nuotinnus, tehtava, avaimet: tuple, varit: dict,
                   kursori: int | None = None, toistopaikka: float | None = None, haamut=(),
                   piilossa=frozenset()):
    """Piirtää tehtävän viivastolle. varit: tapahtuman indeksi -> väri.

    haamut: [(sävel, väri, indeksi)] esim. väärin soitettu sävel näytetään nuotinpäänä.
    toistopaikka: rytmitilan eteneminen neljäsosina (pystyviiva).
    Palauttaa tapahtumien x-koordinaatit.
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
    if tehtava.tila != "note":
        for av, y in ala.items():
            loppu_x = nuotinnus.tahtilaji(pinta, nx, y, tehtava.tahtilaji)
        nx = loppu_x

    def viivasto(av):
        """Jos tehtävän viivasto ei ole näkyvissä (ei pitäisi tapahtua), käytetään ensimmäistä."""
        return av if av in ala else next(iter(ala))

    if tehtava.tila == "note":
        e = tehtava.tapahtumat[0]
        av = viivasto(tehtava.avain)
        x = (nx + x1) / 2 - S
        nuotinnus.nuotti(pinta, x, ala[av], av, e.savelet, tehtava.savellaji, 1.0,
                         varit.get(0, MUSTE), varsi=False)
        for savel, vari, *_ in haamut:
            nuotinnus.nuotti(pinta, x + 4 * S, ala[av], av, (savel,), tehtava.savellaji, 1.0,
                             vari, varsi=False)
        return {}

    tap = tehtava.tapahtumat
    tahti = tehtava.tahdin_pituus
    isku = teoria.iskun_pituus(tehtava.tahtilaji)
    # Viivastoittain kaikki piirrettävä: (alku, kesto, sävelet tai None = tauko, tapahtuman indeksi)
    aanet = {av: [] for av in ala}
    for i, e in enumerate(tap):
        for av, savelet, kesto in tehtava.osat(e):
            aanet[viivasto(av)].append((e.alku, kesto, savelet, i))
    for av, a, kesto in tehtava.tauot:
        aanet[viivasto(av)].append((a, kesto, None, None))
    for lista in aanet.values():
        lista.sort(key=lambda t: t[0])

    # Vaakasijainnit: jokainen alkuhetki saa x:n, ja väli seuraavaan riippuu sen pituudesta.
    # Molemmat viivastot käyttävät samoja hetkiä, joten samanaikaiset nuotit ovat allekkain.
    hetket = sorted({t[0] for lista in aanet.values() for t in lista})
    loppu = tehtava.iskuja
    kertyma, paikka_x = 0.0, {}
    for j, h in enumerate(hetket):
        if abs(h / tahti - round(h / tahti)) < 1e-9:
            kertyma += 0.6          # pieni väli tahtiviivan jälkeen
        paikka_x[h] = kertyma
        kertyma += _vali((hetket[j + 1] if j + 1 < len(hetket) else loppu) - h)
    mittakaava = (x1 - nx - 2.5 * S) / kertyma

    def x_hetkelle(h: float) -> float:
        """Minkä tahansa hetken x: lineaarisesti kahden tunnetun hetken välissä."""
        edellinen = max((k for k in hetket if k <= h + 1e-9), default=hetket[0])
        seuraava = min((k for k in hetket if k > h + 1e-9), default=None)
        xa = nx + paikka_x[edellinen] * mittakaava
        xb = nx + (paikka_x[seuraava] if seuraava is not None else kertyma) * mittakaava
        pituus = (seuraava if seuraava is not None else loppu) - edellinen
        return xa + (xb - xa) * ((h - edellinen) / pituus if pituus > 0 else 0)

    def tahtiviivan_x(t: int) -> float:
        h = t * tahti
        if t >= tehtava.tahdit:
            return x1 - S * 0.9
        return nx + (paikka_x[h] - 0.45) * mittakaava if h in paikka_x else x_hetkelle(h) - S * 0.6

    sijainnit = {i: nx + paikka_x[e.alku] * mittakaava for i, e in enumerate(tap)}
    kirjoitus = tehtava.kirjoitus

    for av, lista in aanet.items():
        y = ala[av]
        j = 0
        while j < len(lista):
            a, kesto, savelet, i = lista[j]
            x = nx + paikka_x[a] * mittakaava
            if savelet is None:
                if kesto >= tahti - 1e-9:        # koko tahdin tauko keskelle tahtia
                    t = int(round(a / tahti))
                    keski = (tahtiviivan_x(t) + tahtiviivan_x(t + 1)) / 2
                    nuotinnus.tauko(pinta, keski - S * 0.5, y, 4.0)
                else:
                    nuotinnus.tauko(pinta, x, y, kesto)
                j += 1
                continue
            if i in piilossa:                    # eteenpäin lukeminen: nuotti on jo peitetty
                j += 1
                continue
            # Palkkiryhmä: peräkkäiset alle neljäsosan nuotit saman iskun sisällä, ilman välejä.
            ryhma = [lista[j]]
            iskun_loppu = (a // isku + 1) * isku
            while (kesto < 1 and j + len(ryhma) < len(lista)):
                seur = lista[j + len(ryhma)]
                edel = ryhma[-1]
                if (seur[2] is None or seur[1] >= 1 or seur[3] in piilossa or seur[0] >= iskun_loppu - 1e-9
                        or abs(edel[0] + edel[1] - seur[0]) > 1e-9):
                    break
                ryhma.append(seur)
            if len(ryhma) >= 2:
                nuotinnus.palkkiryhma(pinta, [nx + paikka_x[r[0]] * mittakaava for r in ryhma], y, av,
                                      [r[2] for r in ryhma], tehtava.savellaji,
                                      [varit.get(r[3], MUSTE) for r in ryhma], [r[1] for r in ryhma], kirjoitus)
                j += len(ryhma)
                continue
            nuotinnus.nuotti(pinta, x, y, av, savelet, tehtava.savellaji, kesto, varit.get(i, MUSTE),
                             kirjoitus=kirjoitus)
            j += 1

    for t in range(1, tehtava.tahdit + 1):
        bx = tahtiviivan_x(t)
        for av, y in ala.items():
            nuotinnus.tahtiviiva(pinta, bx, y, loppu=t == tehtava.tahdit)
    alin_y = max(ala.values())
    if kursori is not None and kursori in sijainnit:
        x = sijainnit[kursori] + nuotinnus.leveys(MUSTA) / 2
        pygame.draw.polygon(pinta, NYKYINEN, [(x - S * 0.5, alin_y + 2.6 * S), (x + S * 0.5, alin_y + 2.6 * S),
                                              (x, alin_y + 1.8 * S)])
    if toistopaikka is not None:
        x = x_hetkelle(min(toistopaikka, loppu)) if toistopaikka < loppu else x1 - S
        ylin = min(ala.values()) - 5 * S
        pygame.draw.line(pinta, (*NYKYINEN,), (round(x), round(ylin)), (round(x), round(alin_y + S)), 2)
    for savel, vari, i in haamut:
        if i in sijainnit:
            # Väärä sävel piirretään sille viivastolle, jolle se luontevimmin kuuluu.
            av = viivasto(tehtava.avain) if len(ala) == 1 else ("treble" if savel >= 60 else "bass")
            nuotinnus.nuotti(pinta, sijainnit[i] + S * 1.3, ala[av], av, (savel,),
                             tehtava.savellaji, 1.0, vari, varsi=False)
    return sijainnit
