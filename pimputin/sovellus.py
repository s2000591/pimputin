"""Pimputtimen pääohjelma: ikkuna, tilat (Note, Melody, Rhythm, Stats), asetukset ja tallennus."""
import random
import sys

import pygame
import pygame.freetype

from . import generaattori, teoria, tallennus
from .aani import Aani
from .arvio import OdottavaArvio, RytmiArvio
from .generaattori import Asetukset
from .nakyma import nuotinnus as nt
from .syote import Midi, Nappaimisto, nyt_ms
from .taito import Taito, ALUEET, RYTMITASOT

LEVEYS, KORKEUS = 1280, 760
TAUSTA = (247, 245, 239)
PALKKI = (232, 229, 220)
TEKSTI = (40, 40, 48)
HIMMEA = (120, 120, 130)
KOROSTUS = (35, 105, 220)

TILAT = [("note", "Note", pygame.K_F1), ("melody", "Melody", pygame.K_F2),
         ("rhythm", "Rhythm", pygame.K_F3), ("stats", "Stats", pygame.K_F4)]

# Koskettimiston kuva: C2..C7 (61 kosketinta, sama kuin Launchkey 61)
KOSK_ALIN, KOSK_YLIN = 36, 96


# Metronomimerkit (SMuFL) rytmisolujen näyttämiseen tilastoissa
RYTMIMERKKI = {"4": "\uE1D2", "2": "\uE1D3", "1": "\uE1D5", "0.5": "\uE1D7", "1.5": "\uE1D5\uE1E7"}


def rytmimerkit(solu: str) -> str:
    return " ".join(RYTMIMERKKI.get(x, x) for x in solu.split("-"))


class Sovellus:
    def __init__(self, tiedosto=None, nayta=True):
        pygame.mixer.pre_init(44100, -16, 1, 256)   # pieni äänipuskuri = pieni viive
        pygame.init()
        self.ruutu = pygame.display.set_mode((LEVEYS, KORKEUS)) if nayta else pygame.Surface((LEVEYS, KORKEUS))
        pygame.display.set_caption("Pimputin")
        self.kello = pygame.time.Clock()
        self.teksti = pygame.freetype.Font(None, 18)
        self.iso = pygame.freetype.Font(None, 26)
        self.pieni = pygame.freetype.Font(None, 14)
        self.nuotinnus = nt.Nuotinnus(15)
        self.rytminuotit = pygame.freetype.Font(str(nt.FONTTI), 22)
        self.rytminuotit.origin = True

        self.tiedosto = tiedosto or (tallennus.kansio() / "pimputin.json")
        d = tallennus.lataa(self.tiedosto)
        self.taito = Taito.sanakirjasta(d.get("taito", {}))
        a = d.get("asetukset", {})
        self.asetukset = Asetukset(tuple(a.get("nuottiavaimet", ["treble"])), a.get("soinnut", False),
                                   a.get("tempo", 72))
        self.aani = Aani()
        self.aani.kaytossa = a.get("aani", True)
        self.midi = Midi()
        self.nappaimisto = Nappaimisto()
        laitteet = self.midi.laitteet()
        toive = a.get("midi")
        if toive in laitteet:
            self.midi.avaa(toive)
        elif laitteet:
            self.midi.avaa(laitteet[0])

        self.tila = a.get("tila", "note")
        if self.tila == "stats":
            self.tila = "note"
        self.rng = random.Random()
        self.painetut: dict = {}          # sävel -> väri koskettimistossa
        self.vihje: set = set()           # oikea vastaus näytetään vihreänä virheen jälkeen
        self.ilmoitus = ("", 0.0)         # (teksti, vanhenemishetki)
        self.viesti = ""                  # tehtävän palauteteksti
        self.napit: list = []             # (rect, toiminto) hiirelle
        self.uusi_tehtava()

    # --- tallennus ------------------------------------------------------------------------------

    def tallenna(self):
        tallennus.tallenna(self.tiedosto, {
            "taito": self.taito.sanakirjaksi(),
            "asetukset": {"nuottiavaimet": list(self.asetukset.nuottiavaimet), "soinnut": self.asetukset.soinnut,
                          "tempo": self.asetukset.tempo, "aani": self.aani.kaytossa, "midi": self.midi.nimi,
                          "tila": self.tila},
        })

    # --- tehtävät -------------------------------------------------------------------------------

    def uusi_tehtava(self):
        self.vihje = set()
        self.varit: dict = {}
        self.haamut: list = []
        self.viesti = ""
        self.valmis_hetki = None
        self.rytmi_kaynnissa = False
        self.rytmi = None
        if self.tila == "note":
            self.tehtava = generaattori.nuottitehtava(self.taito, self.asetukset, self.rng)
        elif self.tila in ("melody", "rhythm"):
            self.tehtava = generaattori.melodiatehtava(self.taito, self.asetukset, self.rng)
        else:
            return
        self.arvio = OdottavaArvio(self.tehtava, nyt_ms()) if self.tila != "rhythm" else None
        if self.tila == "rhythm":
            self.viesti = "Press Space to start (one bar count-in)"

    def aloita_rytmi(self):
        isku = 60000.0 / self.asetukset.tempo
        alku = nyt_ms() + 4 * isku          # yhden tahdin laskutahti
        self.rytmi = RytmiArvio(self.tehtava, self.asetukset.tempo, alku)
        self.rytmi_kaynnissa = True
        self.seuraava_naksu = 0               # monesko isku laskutahdista alkaen
        self.varit, self.haamut, self.viesti = {}, [], ""

    def kirjaa(self, asia: str, oikein: bool, aika):
        self.taito.kirjaa(asia, oikein, aika)
        self.taito.kirjaa(f"savellaji:{self.tehtava.savellaji}", oikein)

    def tehtava_valmis(self):
        self.taito.uusi_kierros()
        for i in self.taito.tarkista_tasot(list(self.asetukset.nuottiavaimet)):
            self.ilmoitus = (i, nyt_ms() + 4000)
        self.tallenna()

    # --- syöte ----------------------------------------------------------------------------------

    def nuotti_alas(self, savel: int, aika: float):
        self.aani.soita(savel)
        self.painetut[savel] = KOROSTUS
        if self.tila in ("note", "melody") and not self.arvio.valmis:
            r = self.arvio.nuotti_alas(savel, aika)
            if r is None:
                return
            e = self.tehtava.tapahtumat[r.indeksi]
            if not r.ratkesi:                       # väärä sävel
                self.painetut[savel] = nt.VAARIN
                self.haamut = [(savel, nt.VAARIN, r.indeksi)]
                self.vihje = set(e.savelet)
                if r.aika_ms is not None:          # ensimmäinen virhe tässä kohdassa
                    self.kirjaa(e.asia, False, None)
                    if self.tila == "melody":
                        self.varit[r.indeksi] = nt.VAARIN
                self.viesti = f"Not {teoria.nimi(savel)}: it is {self.kuvaa(e)}"
                return
            self.painetut[savel] = nt.OIKEIN
            self.haamut, self.vihje = [], set()
            if r.oikein:
                self.kirjaa(e.asia, True, r.aika_ms)
                self.varit[r.indeksi] = nt.OIKEIN
                self.viesti = f"{self.kuvaa(e)}  ✓  {r.aika_ms / 1000:.1f} s"
            else:
                self.varit[r.indeksi] = nt.MYOHASSA
                self.viesti = f"{self.kuvaa(e)}"
            if self.arvio.valmis:
                oikein = sum(1 for t in self.arvio.tulokset if t.oikein)
                if self.tila == "melody":
                    self.viesti = f"Done: {oikein}/{len(self.tehtava.tapahtumat)} right first time"
                self.valmis_hetki = aika + (350 if self.tila == "note" else 1100)
                self.tehtava_valmis()
        elif self.tila == "rhythm" and self.rytmi_kaynnissa:
            r = self.rytmi.nuotti_alas(savel, aika)
            if r is None:
                return
            self.varit[r.indeksi] = nt.OIKEIN if r.oikein else nt.VAARIN
            if not r.oikein:
                self.painetut[savel] = nt.VAARIN

    def nuotti_ylos(self, savel: int):
        self.painetut.pop(savel, None)

    def kuvaa(self, e) -> str:
        if len(e.savelet) == 3:
            return f"{teoria.soinnun_nimi(e.savelet, self.tehtava.savellaji)} chord"
        p = teoria.paikka(e.savelet[0], self.tehtava.savellaji)
        kirjain = teoria.KIRJAIMET[p.diatoninen % 7]
        muutos = teoria.etumerkit(self.tehtava.savellaji)[kirjain]
        if p.etumerkki:
            muutos = {"#": 1, "b": -1, "n": 0}[p.etumerkki]
        merkki = {1: "#", -1: "b", 0: ""}[muutos]
        oktaavi = (e.savelet[0] - muutos) // 12 - 1
        return f"{kirjain}{merkki}{oktaavi}"

    def vaihda_tila(self, tila):
        self.tila = tila
        self.uusi_tehtava()

    def vaihda_avain(self, avain):
        nyk = list(self.asetukset.nuottiavaimet)
        if avain in nyk and len(nyk) > 1:
            nyk.remove(avain)
        elif avain not in nyk:
            nyk.append(avain)
        nyk.sort(key=lambda a: 0 if a == "treble" else 1)
        self.asetukset.nuottiavaimet = tuple(nyk)
        self.uusi_tehtava()
        self.tallenna()

    def seuraava_midilaite(self):
        laitteet = [None] + self.midi.laitteet()
        i = laitteet.index(self.midi.nimi) if self.midi.nimi in laitteet else 0
        self.midi.avaa(laitteet[(i + 1) % len(laitteet)])
        self.ilmoitus = (f"Input: {self.midi.nimi or 'PC keyboard'}", nyt_ms() + 2500)
        self.tallenna()

    def nappain(self, e):
        k = e.key
        for tila, _, nappi in TILAT:
            if k == nappi:
                self.vaihda_tila(tila)
                return
        if k == pygame.K_F5:
            self.vaihda_avain("treble")
        elif k == pygame.K_F6:
            self.vaihda_avain("bass")
        elif k == pygame.K_F7:
            self.asetukset.soinnut = not self.asetukset.soinnut
            self.uusi_tehtava()
            self.tallenna()
        elif k == pygame.K_F8:
            self.aani.kaytossa = not self.aani.kaytossa
            self.tallenna()
        elif k == pygame.K_F9:
            self.seuraava_midilaite()
        elif k == pygame.K_UP:
            self.asetukset.tempo = min(200, self.asetukset.tempo + 4)
        elif k == pygame.K_DOWN:
            self.asetukset.tempo = max(40, self.asetukset.tempo - 4)
        elif k == pygame.K_LEFT:
            self.nappaimisto.oktaavi = max(1, self.nappaimisto.oktaavi - 1)
        elif k == pygame.K_RIGHT:
            self.nappaimisto.oktaavi = min(7, self.nappaimisto.oktaavi + 1)
        elif k == pygame.K_SPACE:
            if self.tila == "rhythm" and not self.rytmi_kaynnissa:
                if self.rytmi is not None:      # edellinen valmis -> uusi tehtävä
                    self.uusi_tehtava()
                self.aloita_rytmi()
            elif self.tila in ("note", "melody"):
                self.uusi_tehtava()             # ohita
        elif k == pygame.K_RETURN and self.tila == "rhythm" and not self.rytmi_kaynnissa and self.rytmi:
            self.aloita_rytmi()                 # sama uudestaan
        else:
            s = self.nappaimisto.savel(e)
            if s is not None:
                self.nuotti_alas(s, nyt_ms())

    # --- ajastetut asiat ------------------------------------------------------------------------

    def paivita(self):
        aika = nyt_ms()
        if self.valmis_hetki and aika >= self.valmis_hetki:
            self.uusi_tehtava()
        if self.tila == "rhythm" and self.rytmi_kaynnissa:
            isku = 60000.0 / self.asetukset.tempo
            alku_laskulle = self.rytmi.alku_ms - 4 * isku
            yhteensa = 4 + int(self.tehtava.iskuja)
            while self.seuraava_naksu < yhteensa and aika >= alku_laskulle + self.seuraava_naksu * isku:
                self.aani.naksu(self.seuraava_naksu % 4 == 0)
                self.seuraava_naksu += 1
            for t in self.rytmi.paata(aika):
                self.varit[t.indeksi] = nt.VAARIN
            if aika > self.rytmi.loppu_ms() + 300:
                self.rytmi.paata(aika + 1e9)
                self.rytmi_valmis()

    def rytmi_valmis(self):
        self.rytmi_kaynnissa = False
        tulokset = self.rytmi.tulokset
        for i, e in enumerate(self.tehtava.tapahtumat):
            t = tulokset.get(i)
            oikea_savel = t is not None and t.soitetut and t.soitetut[0] in e.savelet
            self.taito.kirjaa(e.asia, bool(oikea_savel), None)
            self.varit[i] = nt.OIKEIN if t and t.oikein else nt.VAARIN
        # Rytmisolut tahdeittain: tahti onnistui, jos sen kaikki nuotit osuivat ajallaan.
        for tahti, asia in enumerate(self.tehtava.rytmiasiat):
            tahdin = [i for i, e in enumerate(self.tehtava.tapahtumat) if int(e.alku // 4) == tahti]
            self.taito.kirjaa(asia, all(tulokset[i].ajoitus in ("ok", "early", "late") for i in tahdin))
        lkm = {k: sum(1 for t in tulokset.values() if t.ajoitus == k) for k in ("ok", "early", "late", "miss")}
        oikein = sum(1 for t in tulokset.values() if t.oikein)
        self.viesti = (f"{oikein}/{len(tulokset)} right   on time {lkm['ok']}, early {lkm['early']}, "
                       f"late {lkm['late']}, missed {lkm['miss']}    Space: next  Enter: again")
        self.tehtava_valmis()

    # --- piirto ---------------------------------------------------------------------------------

    def nappi(self, rect, teksti, paalla, toiminto, vihje=""):
        pygame.draw.rect(self.ruutu, KOROSTUS if paalla else (250, 249, 245), rect, border_radius=6)
        pygame.draw.rect(self.ruutu, (200, 198, 190), rect, 1, border_radius=6)
        r = self.teksti.get_rect(teksti)
        self.teksti.render_to(self.ruutu, (rect.centerx - r.width // 2, rect.centery - r.height // 2), teksti,
                              (255, 255, 255) if paalla else TEKSTI)
        if vihje:
            self.pieni.render_to(self.ruutu, (rect.x + 4, rect.bottom + 3), vihje, HIMMEA)
        self.napit.append((rect, toiminto))

    def piirra(self):
        r = self.ruutu
        r.fill(TAUSTA)
        self.napit = []
        pygame.draw.rect(r, PALKKI, (0, 0, LEVEYS, 64))
        self.iso.render_to(r, (16, 18), "Pimputin", TEKSTI)
        x = 150
        for tila, nimi, _ in TILAT:
            self.nappi(pygame.Rect(x, 12, 96, 32), nimi, self.tila == tila, lambda t=tila: self.vaihda_tila(t),
                       f"F{[t for t, *_ in TILAT].index(tila) + 1}")
            x += 104
        x += 24
        av = self.asetukset.nuottiavaimet
        self.nappi(pygame.Rect(x, 12, 84, 32), "Treble", "treble" in av, lambda: self.vaihda_avain("treble"), "F5")
        self.nappi(pygame.Rect(x + 90, 12, 84, 32), "Bass", "bass" in av, lambda: self.vaihda_avain("bass"), "F6")
        self.nappi(pygame.Rect(x + 180, 12, 84, 32), "Chords", self.asetukset.soinnut,
                   lambda: self.nappain(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_F7)), "F7")
        self.nappi(pygame.Rect(x + 270, 12, 84, 32), "Sound", self.aani.kaytossa,
                   lambda: self.nappain(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_F8)), "F8")
        x += 372
        self.teksti.render_to(r, (x, 14), f"{self.asetukset.tempo} BPM", TEKSTI)
        self.pieni.render_to(r, (x, 38), "Up / Down", HIMMEA)
        laite = self.midi.nimi or "PC keyboard"
        self.nappi(pygame.Rect(LEVEYS - 200, 12, 186, 32), laite[:22], False, self.seuraava_midilaite, "F9 input")

        if self.tila == "stats":
            self.piirra_tilastot()
        else:
            alue = pygame.Rect(40, 90, LEVEYS - 80, 400)
            kursori = None
            toisto = None
            if self.tila == "melody" and self.arvio and not self.arvio.valmis:
                kursori = self.arvio.kohta
            if self.tila == "rhythm" and self.rytmi_kaynnissa:
                isku = 60000.0 / self.asetukset.tempo
                p = (nyt_ms() - self.rytmi.alku_ms) / isku
                toisto = p if p >= 0 else None
                if p < 0:
                    self.iso.render_to(r, (LEVEYS // 2 - 10, 100), str(int(-p) + 1 if -p < 4 else 4), KOROSTUS)
            nt.piirra_tehtava(r, alue, self.nuotinnus, self.tehtava, self.asetukset.nuottiavaimet, self.varit,
                              kursori, toisto, self.haamut)
            self.teksti.render_to(r, (40, 510), self.viesti, TEKSTI)
            self.piirra_tilarivi()
        self.piirra_koskettimisto(pygame.Rect(20, KORKEUS - 150, LEVEYS - 40, 130))
        teksti, loppu = self.ilmoitus
        if teksti and nyt_ms() < loppu:
            rr = self.teksti.get_rect(teksti)
            laatikko = pygame.Rect(LEVEYS // 2 - rr.width // 2 - 16, 74, rr.width + 32, 34)
            pygame.draw.rect(r, (255, 248, 210), laatikko, border_radius=8)
            pygame.draw.rect(r, (220, 200, 120), laatikko, 1, border_radius=8)
            self.teksti.render_to(r, (laatikko.x + 16, laatikko.y + 9), teksti, TEKSTI)

    def piirra_tilarivi(self):
        r = self.ruutu
        osuus = self.taito.onnistumisprosentti()
        tasot = [ALUEET[a][self.taito.tasot[a]][0] for a in self.asetukset.nuottiavaimet]
        tiedot = (f"Recent: {osuus * 100:.0f} %    " + "    ".join(tasot) +
                  f"    Keys: {', '.join(self.taito.savellajit())}    Rhythm: {RYTMITASOT[self.taito.tasot['rytmi']][0]}")
        self.pieni.render_to(r, (40, 545), tiedot, HIMMEA)
        heikot = [k for k, _ in self.taito.heikoimmat(5, "nuotti:")]
        if heikot:
            self.pieni.render_to(r, (40, 566), "Practising most: " + ",  ".join(
                f"{teoria.nimi(int(k.split(':')[2]))} ({'T' if 'treble' in k else 'B'})" for k in heikot), HIMMEA)
        if self.midi.nimi is None:
            self.pieni.render_to(r, (40, 587),
                                 f"PC keys: Z S X D C… = C{self.nappaimisto.oktaavi - 1},"
                                 f" Q 2 W 3 E… = C{self.nappaimisto.oktaavi}  (Left/Right: octave)", HIMMEA)

    def piirra_koskettimisto(self, rect):
        r = self.ruutu
        valkoiset = [n for n in range(KOSK_ALIN, KOSK_YLIN + 1) if n % 12 in (0, 2, 4, 5, 7, 9, 11)]
        lev = rect.width / len(valkoiset)
        paikat = {}
        for i, n in enumerate(valkoiset):
            x = rect.x + i * lev
            paikat[n] = x
            vari = self.painetut.get(n) or (nt.OIKEIN if n in self.vihje else (255, 255, 255))
            if self.tila == "stats":
                vari = self.lampovari(n) or vari
            pygame.draw.rect(r, vari, (x, rect.y, lev - 1, rect.height), border_bottom_left_radius=3,
                             border_bottom_right_radius=3)
            pygame.draw.rect(r, (170, 170, 175), (x, rect.y, lev - 1, rect.height), 1)
            if n % 12 == 0:
                self.pieni.render_to(r, (x + 3, rect.bottom - 16), teoria.nimi(n), HIMMEA)
        for n in range(KOSK_ALIN, KOSK_YLIN + 1):
            if n % 12 in (1, 3, 6, 8, 10):
                x = paikat[n - 1] + lev * 0.65
                vari = self.painetut.get(n) or (nt.OIKEIN if n in self.vihje else (30, 30, 34))
                if self.tila == "stats":
                    vari = self.lampovari(n) or vari
                pygame.draw.rect(r, vari, (x, rect.y, lev * 0.7, rect.height * 0.6), border_radius=2)

    def lampovari(self, n):
        """Tilastonäkymässä kosketin väritetään sen mukaan, miten sävel sujuu (punainen -> vihreä)."""
        asiat = [a for k, a in self.taito.asiat.items() if k.startswith("nuotti:") and k.endswith(f":{n}") and a.n]
        if not asiat:
            return None
        o = sum(a.oikein for a in asiat) / len(asiat)
        return (int(220 - 170 * o), int(80 + 110 * o), 80)

    def piirra_tilastot(self):
        r = self.ruutu
        self.iso.render_to(r, (40, 122), "Weakest", TEKSTI)
        y = 162
        for k, a in self.taito.heikoimmat(14):
            osat = k.split(":")
            if osat[0] == "nuotti":
                nimi = f"{teoria.nimi(int(osat[2]))}  ({osat[1]})"
            elif osat[0] == "sointu":
                nimi = f"{teoria.soinnun_nimi(teoria.kolmisointu(int(osat[3]), osat[2]), osat[2])} chord ({osat[1]})"
            elif osat[0] == "rytmi":
                self.teksti.render_to(r, (40, y), "Rhythm", TEKSTI)
                self.rytminuotit.render_to(r, (112, y + 13), rytmimerkit(osat[1]), TEKSTI)
                nimi = None
            else:
                nimi = f"{osat[1]} major"
            if nimi:
                self.teksti.render_to(r, (40, y), nimi, TEKSTI)
            pygame.draw.rect(r, (225, 222, 214), (300, y, 300, 14), border_radius=4)
            pygame.draw.rect(r, self.lampovari_arvo(a.oikein), (300, y, 300 * a.oikein, 14), border_radius=4)
            self.pieni.render_to(r, (612, y + 1), f"{a.oikein * 100:.0f} %   {a.aika_ms / 1000:.1f} s   {a.n}x",
                                 HIMMEA)
            y += 26
        if y == 162:
            self.teksti.render_to(r, (40, y), "Nothing yet. Play a while and come back.", HIMMEA)
        x = 760
        self.iso.render_to(r, (x, 122), "Progress", TEKSTI)
        rivit = [ALUEET[a][self.taito.tasot[a]][0] for a in ("treble", "bass")]
        rivit += [f"Keys: {', '.join(self.taito.savellajit())}",
                  f"Rhythm: {RYTMITASOT[self.taito.tasot['rytmi']][0]}",
                  f"Exercises done: {self.taito.kierros}",
                  f"Recent success: {self.taito.onnistumisprosentti() * 100:.0f} %  (target 80 %)"]
        for i, t in enumerate(rivit):
            self.teksti.render_to(r, (x, 164 + i * 28), t, TEKSTI)
        self.pieni.render_to(r, (40, KORKEUS - 176), "Keyboard colours: how well each note is going (red -> green).",
                             HIMMEA)

    @staticmethod
    def lampovari_arvo(o):
        return (int(220 - 170 * o), int(80 + 110 * o), 80)

    # --- pääsilmukka ----------------------------------------------------------------------------

    def kasittele(self, e) -> bool:
        if e.type == pygame.QUIT:
            return False
        if e.type == pygame.KEYDOWN:
            if e.key == pygame.K_ESCAPE:
                return False
            self.nappain(e)
        elif e.type == pygame.KEYUP:
            s = self.nappaimisto.savel(e)
            if s is not None:
                self.nuotti_ylos(s)
        elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            for rect, toiminto in self.napit:
                if rect.collidepoint(e.pos):
                    toiminto()
                    break
        return True

    def aja(self):
        kaynnissa = True
        while kaynnissa:
            for tyyppi, savel, aika in self.midi.tapahtumat():
                if tyyppi == "alas":
                    self.nuotti_alas(savel, aika)
                else:
                    self.nuotti_ylos(savel)
            for e in pygame.event.get():
                if not self.kasittele(e):
                    kaynnissa = False
            self.paivita()
            self.piirra()
            pygame.display.flip()
            self.kello.tick(120)
        self.tallenna()
        self.midi.sulje()
        pygame.quit()


def main():
    Sovellus().aja()
    sys.exit(0)
