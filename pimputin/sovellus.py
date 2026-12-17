"""Pimputtimen pääohjelma: ikkuna, tilat (Note, Melody, Rhythm, Pieces, Stats), asetukset ja tallennus."""
import random
import sys
import time

import pygame
import pygame.freetype

from . import edistyminen, generaattori, kappaleet, teoria, tallennus, __version__
from .aani import Aani, avoimet_lajit, seuraava_laji
from .arvio import OdottavaArvio, RytmiArvio
from .generaattori import Asetukset
from .nakyma import nuotinnus as nt
from .syote import Midi, Nappaimisto, nyt_ms
from .taito import Taito, ALUEET, RYTMITASOT, KASITYYPIT, KASINIMET

LEVEYS, KORKEUS = 1280, 800
YLAPALKKI = 106
TAUSTA = (247, 245, 239)
PALKKI = (232, 229, 220)
TEKSTI = (40, 40, 48)
HIMMEA = (120, 120, 130)
KOROSTUS = (35, 105, 220)
KULTA = (196, 150, 30)

TILAT = [("note", "Note", pygame.K_F1), ("melody", "Melody", pygame.K_F2), ("rhythm", "Rhythm", pygame.K_F3),
         ("piece", "Pieces", pygame.K_F11), ("stats", "Stats", pygame.K_F4)]
TAHTILAJIVALINNAT = ["auto", "4/4", "3/4", "6/8", "2/4"]
SAVELLAJIVARIT = ["off", "on", "learn"]

# Koskettimiston kuva: C2..C7 (61 kosketinta, sama kuin Launchkey 61)
KOSK_ALIN, KOSK_YLIN = 36, 96

# Onnistumisputki: merkkiääni joka viidennellä, ja bonuskatkelma voi tulla aikaisintaan tästä.
PUTKEN_PORRAS = 5
BONUKSEN_TODENNAKOISYYS = 1 / 14

# Lyhyt selitys virhetyypille (näytetään heti väärän vastauksen jälkeen)
VIRHESELITYS = {
    "accidental": "check the sharps and flats",
    "octave": "right note, wrong octave",
    "clef": "read in the other clef",
    "third": "one line or space off",
    "step": "the neighbouring key",
}
VIRHENIMI = {"step": "Neighbouring key", "third": "One line/space off", "octave": "Wrong octave",
             "clef": "Read in the other clef", "accidental": "Sharp / flat missed", "far": "Far off"}


def keskiarvo_ja_hajonta(x: list) -> tuple:
    ka = sum(x) / len(x)
    return ka, (sum((v - ka) ** 2 for v in x) / len(x)) ** 0.5


def minuutit(s: float) -> str:
    return f"{int(s // 60)}:{int(s % 60):02d}"


class Sovellus:
    def __init__(self, tiedosto=None, nayta=True):
        pygame.mixer.pre_init(44100, -16, 1, 256)   # pieni äänipuskuri = pieni viive
        pygame.init()
        self.ruutu = pygame.display.set_mode((LEVEYS, KORKEUS)) if nayta else pygame.Surface((LEVEYS, KORKEUS))
        pygame.display.set_caption(f"Pimputin {__version__}")
        self.kello = pygame.time.Clock()
        self.teksti = pygame.freetype.Font(None, 18)
        self.iso = pygame.freetype.Font(None, 26)
        self.pieni = pygame.freetype.Font(None, 14)
        self.nuotinnus = nt.Nuotinnus(15)

        self.tiedosto = tiedosto or (tallennus.kansio() / "pimputin.json")
        self.lokitiedosto = self.tiedosto.with_name(self.tiedosto.stem + "-loki.jsonl")
        d = tallennus.lataa(self.tiedosto)
        self.taito = Taito.sanakirjasta(d.get("taito", {}))
        self.paivakirja = edistyminen.Paivakirja(list(d.get("paivakirja", {}).get("sessiot", [])))
        a = d.get("asetukset", {})
        self.asetukset = Asetukset(tuple(a.get("nuottiavaimet", ["treble"])), a.get("soinnut", False),
                                   a.get("tempo", 72), a.get("ennakko", 0), a.get("tahtilaji", "auto"),
                                   a.get("kadet", False), a.get("autotempo", True))
        self.savellajivarit = a.get("savellajivarit", "off")
        self.paras_putki = a.get("paras_putki", 0)
        self.aani = Aani()
        self.aani.kaytossa = a.get("aani", True)
        if a.get("aanilaji") in avoimet_lajit(self.taito.kierros):
            self.aani.vaihda_laji(a["aanilaji"])
        self.midi = Midi()
        self.nappaimisto = Nappaimisto()
        laitteet = self.midi.laitteet()
        toive = a.get("midi")
        if toive in laitteet:
            self.midi.avaa(toive)
        elif laitteet:
            self.midi.avaa(laitteet[0])

        self.katkelmat = kappaleet.lataa()
        self.kappale = None               # Pieces-tilassa soitettava katkelma
        self.jono: list = []              # katkelman vielä soittamattomat ruudut
        self.kappaleen_tulos = [0, 0]     # [oikein ensimmäisellä, kohtia] koko katkelmasta
        self.bonus = False                # seuraava tehtävä on yllätyskatkelma

        self.tila = a.get("tila", "note")
        if self.tila == "stats":
            self.tila = "note"
        self.tilastosivu = 0
        self.rng = random.Random()
        self.painetut: dict = {}          # sävel -> väri koskettimistossa
        self.vihje: set = set()           # oikea vastaus näytetään vihreänä virheen jälkeen
        self.ilmoitukset: list = []       # [(teksti, kesto_ms)]; näytetään yksi kerrallaan
        self.ilmoitus_loppuu = 0.0
        self.viesti = ""                  # tehtävän palauteteksti
        self.napit: list = []             # (rect, toiminto) hiirelle
        self.lokipuskuri: list = []       # tapahtumalokiin menevät rivit, kirjoitetaan tehtävän lopussa

        # Tämän harjoittelukerran tila
        self.sessio: list = []            # tulokset (väsymyksen huomaamiseen)
        self.sessio_alku = nyt_ms()
        self.tauko_ehdotettu = -1e12
        self.putki = 0                    # peräkkäiset ensimmäisellä oikein menneet kohdat
        self.kerran_paras_putki = 0
        self.ennatys_ilmoitettu = -1e12
        self.avattu_tanaan: list = []
        self.alussa = {k: (x.n, x.oikein, x.aika_ms) for k, x in self.taito.asiat.items()}
        self.yhteenveto = None            # yhteenvetoruudun rivit, kun se on näkyvissä
        self.yhteenveto_naytetty = False
        # Lämmittely: kerran alussa muutama tehtävä jo hallitusta aineistosta (jos historiaa on).
        if self.taito.kierros >= 30:
            self.taito.lammittely = 4
        self.uusi_tehtava()

    # --- tallennus ------------------------------------------------------------------------------

    def tallenna(self):
        tallennus.lisaa_lokiin(self.lokitiedosto, self.lokipuskuri)
        self.lokipuskuri = []
        tallennus.tallenna(self.tiedosto, {
            "taito": self.taito.sanakirjaksi(),
            "paivakirja": {"sessiot": self.paivakirja.sessiot},
            "asetukset": {"nuottiavaimet": list(self.asetukset.nuottiavaimet), "soinnut": self.asetukset.soinnut,
                          "tempo": self.asetukset.tempo, "ennakko": self.asetukset.ennakko,
                          "tahtilaji": self.asetukset.tahtilaji, "kadet": self.asetukset.kadet,
                          "autotempo": self.asetukset.autotempo, "savellajivarit": self.savellajivarit,
                          "aani": self.aani.kaytossa, "aanilaji": self.aani.laji, "midi": self.midi.nimi,
                          "tila": self.tila, "paras_putki": self.paras_putki},
        })

    def ilmoita(self, teksti: str, kesto_ms: float = 4000):
        self.ilmoitukset.append((teksti, kesto_ms))

    # --- tehtävät -------------------------------------------------------------------------------

    def uusi_tehtava(self):
        self.vihje = set()
        self.varit: dict = {}
        self.haamut: list = []
        self.viesti = ""
        self.valmis_hetki = None
        self.rytmi_kaynnissa = False
        self.rytmi = None
        if self.tila == "stats":
            return
        if self.tila == "piece":
            if not self.jono:
                self.aloita_kappale(self.valitse_kappale())
            self.tehtava = self.jono.pop(0)
        elif self.bonus and self.tila in ("note", "melody") and not self.jono:
            # Yllätys: oikea katkelma kesken harjoittelun (vain ensimmäinen ruutu).
            self.bonus = False
            k = self.valitse_kappale()
            self.kappale = k
            self.tehtava = kappaleet.tehtavat(k, self.asetukset.nuottiavaimet)[0]
            self.ilmoita(f"Bonus: a real piece!  {k.otsikko}", 5000)
        elif self.tila == "note":
            self.tehtava = generaattori.nuottitehtava(self.taito, self.asetukset, self.rng)
        else:
            self.tehtava = generaattori.melodiatehtava(self.taito, self.asetukset, self.rng)
        self.arvio = OdottavaArvio(self.tehtava, nyt_ms()) if self.tila != "rhythm" else None
        if self.tila == "rhythm":
            self.viesti = "Press Space to start (one bar count-in)"

    def valitse_kappale(self):
        """Arpoo avoimista katkelmista: uudet ja heikommin menneet useammin."""
        auki = kappaleet.avoinna(self.katkelmat, self.taito)
        asia = self.taito.arvo([k.asia for k in auki], self.rng)
        return next(k for k in auki if k.asia == asia)

    def aloita_kappale(self, k):
        self.kappale = k
        self.jono = kappaleet.tehtavat(k, self.asetukset.nuottiavaimet)
        self.kappaleen_tulos = [0, 0]

    def iskuja_tahdissa(self) -> int:
        return round(self.tehtava.tahdin_pituus / teoria.iskun_pituus(self.tehtava.tahtilaji))

    def aloita_rytmi(self):
        nelj = 60000.0 / self.asetukset.tempo
        alku = nyt_ms() + self.tehtava.tahdin_pituus * nelj       # yhden tahdin laskutahti
        self.rytmi = RytmiArvio(self.tehtava, self.asetukset.tempo, alku)
        self.rytmi_kaynnissa = True
        self.seuraava_naksu = 0               # monesko isku laskutahdista alkaen
        self.varit, self.haamut, self.viesti = {}, [], ""

    def kirjaa(self, e, oikein: bool, aika):
        """Kirjaa soitetun kohdan kaikki asiat taitomalliin ja tapahtumalokiin."""
        asiat = e.asiat or (e.asia,)
        for i, asia in enumerate(asiat):
            ennatys = self.taito.kirjaa(asia, oikein, aika, laske=(i == 0))
            self.lokipuskuri.append({"t": round(time.time(), 1), "a": asia, "ok": oikein,
                                     "ms": None if aika is None else round(aika), "tila": self.tila})
            if ennatys and nyt_ms() - self.ennatys_ilmoitettu > 20000 and len(asiat) == 1:
                self.ennatys_ilmoitettu = nyt_ms()
                self.ilmoita(f"New personal best: {self.asian_nimi(asia)}  {aika / 1000:.2f} s", 3000)
        self.taito.kirjaa(f"savellaji:{self.tehtava.savellaji}", oikein, laske=False)
        self.putkeen(oikein)

    def putkeen(self, oikein: bool):
        """Onnistumisputki: pieni nouseva merkkiääni joka viidennellä, virhe nollaa hiljaa."""
        if not oikein:
            self.putki = 0
            return
        self.putki += 1
        self.kerran_paras_putki = max(self.kerran_paras_putki, self.putki)
        self.paras_putki = max(self.paras_putki, self.putki)
        if self.putki % PUTKEN_PORRAS == 0:
            self.aani.pling(self.putki // PUTKEN_PORRAS - 1)

    def tehtava_valmis(self, oikein: int, kohtia: int):
        """Tehtävän jälkeen: tasot, avautuvat asiat, päiväkirja, yhteenveto ja tallennus."""
        auki_ennen = {k.asia for k in kappaleet.avoinna(self.katkelmat, self.taito)}
        aanet_ennen = avoimet_lajit(self.taito.kierros)
        self.taito.uusi_kierros()
        if self.tehtava.tila == "melody":
            self.taito.kirjaa(f"tahtilaji:{self.tehtava.tahtilaji[0]}/{self.tehtava.tahtilaji[1]}",
                              oikein >= 0.8 * kohtia, laske=False)
            if self.tehtava.kadet:
                self.taito.kirjaa("kadet:" + self.tehtava.kadet, oikein >= 0.9 * kohtia, laske=False)
        uudet = self.taito.tarkista_tasot(list(self.asetukset.nuottiavaimet),
                                          generaattori.tason_rytmiasiat(self.taito.tasot["rytmi"]))
        uudet_kappaleet = [k for k in kappaleet.avoinna(self.katkelmat, self.taito) if k.asia not in auki_ennen]
        if len(uudet_kappaleet) == 1:
            uudet.append(f"New piece unlocked: {uudet_kappaleet[0].otsikko}")
        elif uudet_kappaleet:
            uudet.append(f"{len(uudet_kappaleet)} new pieces unlocked (Pieces, F11)")
        for nimi in avoimet_lajit(self.taito.kierros):
            if nimi not in aanet_ennen:
                uudet.append(f"New sound unlocked: {nimi}  (Shift+F8 to switch)")
        for u in uudet:
            self.ilmoita(u, 4500)
            self.avattu_tanaan.append(u)
        if uudet:
            self.aani.fanfaari()
        self.tarkista_vasymys()
        self.paivakirja.kirjaa_tehtava(time.time(), self.tila, oikein, kohtia)
        # Yllätys: hyvän putken aikana seuraava tehtävä voi olla oikea katkelma.
        if (self.tila in ("note", "melody") and self.tehtava.tila != "piece" and self.putki >= PUTKEN_PORRAS
                and self.rng.random() < BONUKSEN_TODENNAKOISYYS):
            self.bonus = True
        # Lyhyt kerta, jolla on loppu: yhteenveto kerran, kun tavoiteaika täyttyy.
        if not self.yhteenveto_naytetty and self.paivakirja.kesto_s() >= edistyminen.KERRAN_TAVOITE_S:
            self.yhteenveto_naytetty = True
            self.nayta_yhteenveto()
        self.tallenna()

    # --- syöte ----------------------------------------------------------------------------------

    def nuotti_alas(self, savel: int, aika: float):
        self.aani.soita(savel)
        self.painetut[savel] = KOROSTUS
        if self.yhteenveto:                      # yhteenveto pois myös koskettimelta
            self.yhteenveto = None
            return
        if self.tila in ("note", "melody", "piece") and not self.arvio.valmis:
            r = self.arvio.nuotti_alas(savel, aika)
            if r is None:
                return
            e = self.tehtava.tapahtumat[r.indeksi]
            if not r.ratkesi:                       # väärä sävel
                self.painetut[savel] = nt.VAARIN
                self.haamut = [(savel, nt.VAARIN, r.indeksi)]
                self.vihje = set(e.savelet)
                tyyppi = None
                if r.aika_ms is not None:          # ensimmäinen virhe tässä kohdassa
                    self.kirjaa(e, False, None)
                    for k in self.kontekstit(r.indeksi):
                        self.taito.kirjaa(k, False, None, laske=False)
                    tyyppi = self.kirjaa_vaara(e, savel)
                    if self.tehtava.tila != "note":
                        self.varit[r.indeksi] = nt.VAARIN
                self.viesti = f"Not {teoria.savelen_nimi(savel, self.tehtava.savellaji)}: it is {self.kuvaa(e)}"
                if tyyppi in VIRHESELITYS:
                    self.viesti += f"   ({VIRHESELITYS[tyyppi]})"
                return
            self.painetut[savel] = nt.OIKEIN
            self.haamut, self.vihje = [], set()
            if r.oikein:
                self.kirjaa(e, True, r.aika_ms)
                for k in self.kontekstit(r.indeksi):
                    self.taito.kirjaa(k, True, r.aika_ms, laske=False)
                if e.asia.startswith("sointu:"):
                    self.taito.kirjaa("muoto:" + e.asia.rsplit(":", 1)[1], True, r.aika_ms, laske=False)
                self.varit[r.indeksi] = nt.OIKEIN
                self.viesti = f"{self.kuvaa(e)}   {r.aika_ms / 1000:.1f} s"
                if r.hajonta_ms is not None:
                    self.taito.kirjaa_hajonta(r.hajonta_ms)
                    self.viesti += f"   together within {r.hajonta_ms:.0f} ms (pianists: about 15 ms)"
            else:
                self.varit[r.indeksi] = nt.MYOHASSA
                self.viesti = f"{self.kuvaa(e)}"
                if e.asia.startswith("sointu:"):
                    self.taito.kirjaa("muoto:" + e.asia.rsplit(":", 1)[1], False, laske=False)
            if self.arvio.valmis:
                self.odottava_valmis(aika)
        elif self.tila == "rhythm" and self.rytmi_kaynnissa:
            r = self.rytmi.nuotti_alas(savel, aika)
            if r is None:
                return
            e = self.tehtava.tapahtumat[r.indeksi]
            kesken = len(r.soitetut) < len(e.savelet) and set(r.soitetut) <= set(e.savelet)
            self.varit[r.indeksi] = nt.OIKEIN if r.oikein else nt.MYOHASSA if kesken else nt.VAARIN
            if not r.oikein and not kesken:
                self.painetut[savel] = nt.VAARIN
                if savel not in e.savelet:
                    self.kirjaa_vaara(e, savel)

    def odottava_valmis(self, aika: float):
        """Note-, Melody- ja Pieces-tilan tehtävä tuli valmiiksi."""
        oikein = sum(1 for t in self.arvio.tulokset if t.oikein)
        kohtia = len(self.tehtava.tapahtumat)
        viive = 350
        if self.tehtava.tila == "melody":
            self.viesti = f"Done: {oikein}/{kohtia} right first time"
            self.kirjaa_kuviot()
            if self.asetukset.ennakko:
                self.taito.kirjaa(f"ennakko:{self.asetukset.ennakko}", oikein == kohtia, laske=False)
            viive = 1100
        elif self.tehtava.tila == "piece":
            self.kappaleen_tulos[0] += oikein
            self.kappaleen_tulos[1] += kohtia
            viive = 500
            if not self.jono or self.tila != "piece":       # katkelman viimeinen ruutu (tai bonus)
                o, n = (oikein, kohtia) if self.tila != "piece" else self.kappaleen_tulos
                opittu = o >= 0.9 * n
                self.taito.kirjaa(self.kappale.asia, opittu, laske=False)
                self.viesti = f"{self.kappale.otsikko}:  {o}/{n} right first time"
                self.viesti += "   Learned!" if opittu else "   Enter: again"
                viive = 2600
        self.valmis_hetki = aika + viive
        self.tehtava_valmis(oikein, kohtia)

    def nuotti_ylos(self, savel: int):
        self.painetut.pop(savel, None)

    def kuvaa(self, e) -> str:
        if len(e.osat) > 1:
            return " + ".join(teoria.otteen_nimi(s, self.tehtava.savellaji) for _, s, _ in e.osat)
        return teoria.otteen_nimi(e.savelet, self.tehtava.savellaji)

    def kirjaa_vaara(self, e, savel: int):
        """Luokittelee väärän sävelen ja kirjaa sen analyysia varten (vain yhden nuotin kohdat)."""
        if len(e.savelet) != 1:
            return None
        avain = self.tehtava.osat(e)[0][0]
        tyyppi = teoria.virhetyyppi(e.savelet[0], savel, avain, self.tehtava.savellaji,
                                    len(self.asetukset.nuottiavaimet) == 2)
        self.taito.kirjaa_virhe(avain, e.savelet[0], savel, tyyppi)
        return tyyppi

    def kontekstit(self, i: int) -> list:
        """Mihin lukutilanteisiin tehtävän nuotti i kuuluu (epäröintikarttaa varten)."""
        e = self.tehtava.tapahtumat[i]
        if len(e.savelet) != 1:
            return []
        avain = self.tehtava.osat(e)[0][0]
        p = self.tehtava.kirjoitus.get(e.savelet[0]) or teoria.paikka(e.savelet[0], self.tehtava.savellaji)
        tulos = []
        askel = p.askel(avain)
        if askel < -1 or askel > 9:
            tulos.append("konteksti:ledger line")
        if p.etumerkki or teoria.etumerkit(self.tehtava.savellaji)[teoria.KIRJAIMET[p.diatoninen % 7]]:
            tulos.append("konteksti:sharp or flat")
        if self.tehtava.askeleet and 0 < i <= len(self.tehtava.askeleet):
            a = abs(self.tehtava.askeleet[i - 1])
            tulos.append("konteksti:" + ("repeated note" if a == 0 else "step" if a == 1 else
                                         "third" if a == 2 else "leap (4th or more)"))
        return tulos

    def kirjaa_kuviot(self):
        """Melodian jälkeen: jokainen neljän nuotin kuvio onnistui, jos sen kaikki nuotit menivät
        oikein ensimmäisellä yrityksellä."""
        tulos = {t.indeksi: t for t in self.arvio.tulokset}
        ask = self.tehtava.askeleet
        for i in range(len(ask) - 2):
            osat = [tulos.get(j) for j in range(i, i + 4)]
            ok = all(t is not None and t.oikein for t in osat)
            ajat = [t.aika_ms for t in osat[1:] if t is not None and t.oikein and t.aika_ms is not None]
            self.taito.kirjaa("kuvio:" + teoria.kuvio(tuple(ask[i:i + 3])), ok,
                              sum(ajat) / len(ajat) if ok and ajat else None, laske=False)

    def tarkista_vasymys(self):
        """Jos tarkkuus on pudonnut selvästi session parhaasta, ehdotetaan taukoa (rauhallisesti,
        enintään kerran kymmenessä minuutissa)."""
        self.sessio.append(self.taito.viimeiset[-1] if self.taito.viimeiset else True)
        aika = nyt_ms()
        if len(self.sessio) < 80 or aika - self.sessio_alku < 10 * 60000 or aika - self.tauko_ehdotettu < 10 * 60000:
            return
        nyt = sum(self.sessio[-30:]) / 30
        paras = max(sum(self.sessio[i:i + 30]) / 30 for i in range(0, len(self.sessio) - 30, 10))
        if nyt < paras - 0.15:
            self.tauko_ehdotettu = aika
            self.ilmoita("Accuracy has dipped a little. A short break might help.", 8000)

    # --- yhteenveto -----------------------------------------------------------------------------

    def nayta_yhteenveto(self):
        """Harjoittelukerran yhteenveto: lyhyesti, ja aina yksi konkreettinen parannus."""
        s = self.paivakirja.sessiot[-1] if self.paivakirja.sessiot else None
        rivit = []
        if s and s["tehtavia"]:
            osuus = s["oikein"] / max(1, s["kohtia"]) * 100
            rivit.append(f"{minuutit(s['loppu'] - s['alku'])} min    {s['tehtavia']} exercises    "
                         f"{osuus:.0f} % right first time")
        else:
            rivit.append("No exercises yet in this session.")
        p = edistyminen.paras_parannus(self.alussa, self.taito)
        if p:
            rivit.append(f"Biggest improvement: {self.asian_nimi(p[0])}   {p[1] / 1000:.1f} s  ->  {p[2] / 1000:.1f} s")
        avoimet = self.taito.nuottiasiat(list(self.asetukset.nuottiavaimet))
        rivit.append(f"Notes mastered: {self.taito.hallussa(avoimet)} / {len(avoimet)}")
        if self.kerran_paras_putki >= PUTKEN_PORRAS:
            rivit.append(f"Longest streak today: {self.kerran_paras_putki}"
                         + ("  (your best ever!)" if self.kerran_paras_putki >= self.paras_putki else ""))
        for u in self.avattu_tanaan[-4:]:
            rivit.append(u)
        viikko = sum(self.paivakirja.viikon_paivat(time.time()))
        rivit.append(f"This week: {viikko} of {edistyminen.VIIKKOTAVOITE} practice days"
                     + ("  (goal reached)" if viikko >= edistyminen.VIIKKOTAVOITE else ""))
        self.yhteenveto = rivit

    # --- asetusten vaihto -----------------------------------------------------------------------

    def vaihda_tila(self, tila):
        if tila == "stats" and self.tila == "stats":
            self.tilastosivu = 1 - self.tilastosivu       # F4 uudestaan: toinen sivu
            return
        self.tila = tila
        self.jono = []
        self.uusi_tehtava()

    def vaihda_avain(self, avain):
        nyk = list(self.asetukset.nuottiavaimet)
        if avain in nyk and len(nyk) > 1:
            nyk.remove(avain)
        elif avain not in nyk:
            nyk.append(avain)
        nyk.sort(key=lambda a: 0 if a == "treble" else 1)
        self.asetukset.nuottiavaimet = tuple(nyk)
        if len(nyk) < 2:
            self.asetukset.kadet = False
        self.jono = []
        self.uusi_tehtava()
        self.tallenna()

    def vaihda_kadet(self):
        """Kädet yhdessä päälle tai pois. Päälle kytkiessä molemmat nuottiavaimet tulevat käyttöön."""
        self.asetukset.kadet = not self.asetukset.kadet
        if self.asetukset.kadet:
            self.asetukset.nuottiavaimet = ("treble", "bass")
            if self.tila == "note":
                self.tila = "melody"
            self.ilmoita(f"Hands together: {KASINIMET[KASITYYPIT[self.taito.tasot['kadet']]]}", 3000)
        self.jono = []
        self.uusi_tehtava()
        self.tallenna()

    def vaihda_tahtilaji(self):
        i = TAHTILAJIVALINNAT.index(self.asetukset.tahtilaji) if self.asetukset.tahtilaji in TAHTILAJIVALINNAT else 0
        self.asetukset.tahtilaji = TAHTILAJIVALINNAT[(i + 1) % len(TAHTILAJIVALINNAT)]
        if self.tila in ("melody", "rhythm"):
            self.uusi_tehtava()
        self.tallenna()

    def vaihda_savellajivarit(self):
        self.savellajivarit = SAVELLAJIVARIT[(SAVELLAJIVARIT.index(self.savellajivarit) + 1) % 3]
        self.ilmoita({"off": "Key colours: off",
                      "on": "Key colours: notes changed by the key signature are coloured",
                      "learn": "Key colours: only in keys you are still learning"}[self.savellajivarit], 3500)
        self.tallenna()

    def varit_paalla(self) -> bool:
        """Näytetäänkö sävellajin värit tässä tehtävässä. 'learn': vain kun sävellaji ei vielä suju."""
        if self.savellajivarit == "on":
            return True
        if self.savellajivarit == "learn":
            a = self.taito.asiat.get(f"savellaji:{self.tehtava.savellaji}")
            return a is None or a.n < 40 or a.oikein < 0.9
        return False

    def vaihda_aanilaji(self):
        auki = avoimet_lajit(self.taito.kierros)
        self.aani.vaihda_laji(auki[(auki.index(self.aani.laji) + 1) % len(auki)])
        s = seuraava_laji(self.taito.kierros)
        self.ilmoita(f"Sound: {self.aani.laji}" + (f"   (next: {s[0]} at {s[1]} exercises)" if s else ""), 3000)
        self.tallenna()

    def seuraava_midilaite(self):
        laitteet = [None] + self.midi.laitteet()
        i = laitteet.index(self.midi.nimi) if self.midi.nimi in laitteet else 0
        self.midi.avaa(laitteet[(i + 1) % len(laitteet)])
        self.ilmoita(f"Input: {self.midi.nimi or 'PC keyboard'}", 2500)
        self.tallenna()

    def nappain(self, e):
        k = e.key
        if self.yhteenveto:                      # yhteenveto pois millä tahansa näppäimellä
            self.yhteenveto = None
            return
        for tila, _, nappi in TILAT:
            if k == nappi:
                self.vaihda_tila(tila)
                return
        vaihto = bool(getattr(e, "mod", 0) & pygame.KMOD_SHIFT)
        if k == pygame.K_F5:
            self.vaihda_avain("treble")
        elif k == pygame.K_F6:
            self.vaihda_avain("bass")
        elif k == pygame.K_F7:
            self.asetukset.soinnut = not self.asetukset.soinnut
            self.uusi_tehtava()
            self.tallenna()
        elif k == pygame.K_F8 and vaihto:
            self.vaihda_aanilaji()
        elif k == pygame.K_F8:
            self.aani.kaytossa = not self.aani.kaytossa
            self.tallenna()
        elif k == pygame.K_F9:
            self.seuraava_midilaite()
        elif k == pygame.K_F10:
            self.asetukset.ennakko = (self.asetukset.ennakko + 1) % 4
            self.ilmoita("Read ahead: off" if not self.asetukset.ennakko else
                         f"Read ahead: the next {self.asetukset.ennakko} note(s) are hidden. Read before you play!")
            if self.tila not in ("melody", "piece"):
                self.tila = "melody"
            self.uusi_tehtava()
            self.tallenna()
        elif k == pygame.K_F12:
            self.vaihda_kadet()
        elif k == pygame.K_TAB:
            self.vaihda_tahtilaji()
        elif k == pygame.K_BACKSPACE:
            self.vaihda_savellajivarit()
        elif k == pygame.K_HOME:
            self.asetukset.autotempo = not self.asetukset.autotempo
            self.ilmoita("Tempo: adjusts by itself in Rhythm" if self.asetukset.autotempo else "Tempo: manual", 2500)
            self.tallenna()
        elif k == pygame.K_END:
            self.nayta_yhteenveto()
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
            elif self.tila in ("note", "melody", "piece"):
                self.jono = []
                self.uusi_tehtava()             # ohita
        elif k == pygame.K_RETURN and self.tila == "rhythm" and not self.rytmi_kaynnissa and self.rytmi:
            self.aloita_rytmi()                 # sama uudestaan
        elif k == pygame.K_RETURN and self.tila == "piece" and self.kappale:
            self.aloita_kappale(self.kappale)   # sama katkelma alusta
            self.uusi_tehtava()
        else:
            s = self.nappaimisto.savel(e)
            if s is not None:
                self.nuotti_alas(s, nyt_ms())

    # --- ajastetut asiat ------------------------------------------------------------------------

    def paivita(self):
        aika = nyt_ms()
        if self.valmis_hetki and aika >= self.valmis_hetki and not self.yhteenveto:
            self.uusi_tehtava()
        if self.tila == "rhythm" and self.rytmi_kaynnissa:
            nelj = 60000.0 / self.asetukset.tempo
            vali = teoria.iskun_pituus(self.tehtava.tahtilaji) * nelj     # naksujen väli
            tahdissa = self.iskuja_tahdissa()
            alku_laskulle = self.rytmi.alku_ms - self.tehtava.tahdin_pituus * nelj
            yhteensa = (self.tehtava.tahdit + 1) * tahdissa
            while self.seuraava_naksu < yhteensa and aika >= alku_laskulle + self.seuraava_naksu * vali:
                self.aani.naksu(self.seuraava_naksu % tahdissa == 0)
                self.seuraava_naksu += 1
            for t in self.rytmi.paata(aika):
                self.varit[t.indeksi] = nt.VAARIN
            if aika > self.rytmi.loppu_ms() + 300:
                self.rytmi.paata(aika + 1e9)
                self.rytmi_valmis()

    def rytmi_valmis(self):
        self.rytmi_kaynnissa = False
        tulokset = self.rytmi.tulokset
        tap = self.tehtava.tapahtumat
        for i, e in enumerate(tap):
            t = tulokset.get(i)
            oikeat_savelet = t is not None and bool(t.soitetut) and set(e.savelet) <= set(t.soitetut)
            for j, asia in enumerate(e.asiat or (e.asia,)):
                self.taito.kirjaa(asia, oikeat_savelet, None, laske=(j == 0))
                self.lokipuskuri.append({"t": round(time.time(), 1), "a": asia, "ok": oikeat_savelet,
                                         "ms": None, "tila": "rhythm"})
            self.varit[i] = nt.OIKEIN if t and t.oikein else nt.VAARIN
            self.putkeen(bool(t and t.oikein))
        # Rytmilohkot: lohko onnistui, jos sen kaikki nuotit osuivat ajallaan. Taukolohko onnistui,
        # jos tauon jälkeinen nuotti ei tullut etuajassa (se on tauon tyypillinen virhe).
        ajallaan = ("ok", "early", "late")
        for asia, indeksit, alku, pituus in self.tehtava.rytmiasiat:
            if indeksit:
                ok = all(tulokset[i].ajoitus in ajallaan for i in indeksit)
            else:
                seuraava = next((i for i, e in enumerate(tap) if e.alku >= alku + pituus - 1e-9), None)
                ok = seuraava is None or tulokset[seuraava].ajoitus in ("ok", "late")
            self.taito.kirjaa(asia, ok, laske=False)
        lkm = {k: sum(1 for t in tulokset.values() if t.ajoitus == k) for k in ("ok", "early", "late", "miss")}
        oikein = sum(1 for t in tulokset.values() if t.oikein)
        virheet = [t.aika_ms for t in tulokset.values() if t.aika_ms is not None and t.ajoitus != "miss"]
        self.viesti = (f"{oikein}/{len(tulokset)} right   on time {lkm['ok']}, early {lkm['early']}, "
                       f"late {lkm['late']}, missed {lkm['miss']}")
        if len(virheet) >= 3:
            self.taito.kirjaa_ajoitus(virheet)
            ka, haj = keskiarvo_ja_hajonta(virheet)
            suunta = "rushing" if ka < -30 else "dragging" if ka > 30 else "steady"
            self.viesti += f"   {suunta} ({ka:+.0f} ms), spread {haj:.0f} ms"
        # Tempo säätyy portaattomasti: kun kaikki osuu, vähän nopeammin; kun ei, selvästi hitaammin.
        if self.asetukset.autotempo and tulokset:
            if oikein == len(tulokset) and lkm["ok"] >= 0.8 * len(tulokset):
                self.asetukset.tempo = min(160, self.asetukset.tempo + 2)
            elif oikein < 0.6 * len(tulokset):
                self.asetukset.tempo = max(48, self.asetukset.tempo - 4)
        self.viesti += "    Space: next  Enter: again"
        self.tehtava_valmis(oikein, len(tulokset))

    # --- piirto ---------------------------------------------------------------------------------

    def nappi(self, rect, teksti, paalla, toiminto, vihje=""):
        pygame.draw.rect(self.ruutu, KOROSTUS if paalla else (250, 249, 245), rect, border_radius=6)
        pygame.draw.rect(self.ruutu, (200, 198, 190), rect, 1, border_radius=6)
        fontti = self.teksti if self.teksti.get_rect(teksti).width <= rect.width - 8 else self.pieni
        r = fontti.get_rect(teksti)
        fontti.render_to(self.ruutu, (rect.centerx - r.width // 2, rect.centery - r.height // 2), teksti,
                         (255, 255, 255) if paalla else TEKSTI)
        if vihje:
            self.pieni.render_to(self.ruutu, (rect.x + 4, rect.bottom + 3), vihje, HIMMEA)
        self.napit.append((rect, toiminto))

    def paina(self, nappain, mod=0):
        """Hiiren napit tekevät saman kuin vastaava näppäin."""
        return lambda: self.nappain(pygame.event.Event(pygame.KEYDOWN, key=nappain, mod=mod))

    def piirra_ylapalkki(self):
        r = self.ruutu
        pygame.draw.rect(r, PALKKI, (0, 0, LEVEYS, YLAPALKKI))
        self.iso.render_to(r, (16, 14), "Pimputin", TEKSTI)
        # Rivi 1: tilat
        x = 150
        for tila, nimi, nappain in TILAT:
            self.nappi(pygame.Rect(x, 8, 92, 30), nimi, self.tila == tila, lambda t=tila: self.vaihda_tila(t),
                       pygame.key.name(nappain).upper())
            x += 100
        # Viikkotavoite: seitsemän pistettä maanantaista sunnuntaihin
        viikko = self.paivakirja.viikon_paivat(time.time())
        tanaan = time.localtime().tm_wday
        x = 690
        self.pieni.render_to(r, (x, 10), f"This week {sum(viikko)}/{edistyminen.VIIKKOTAVOITE}", HIMMEA)
        for i, ok in enumerate(viikko):
            keski = (x + 8 + i * 20, 36)
            pygame.draw.circle(r, nt.OIKEIN if ok else (212, 209, 200), keski, 7)
            if i == tanaan:
                pygame.draw.circle(r, TEKSTI, keski, 8, 1)
        # Putki
        if self.putki >= 3:
            vari = KULTA if self.putki >= PUTKEN_PORRAS else HIMMEA
            self.teksti.render_to(r, (850, 16), f"Streak {self.putki}", vari)
        laite = self.midi.nimi or "PC keyboard"
        self.nappi(pygame.Rect(LEVEYS - 150, 8, 138, 30), laite[:15], False, self.seuraava_midilaite, "F9 input")
        # Rivi 2: asetukset
        av = self.asetukset.nuottiavaimet
        y, h = 58, 28
        x = 150
        napit = [
            (70, "Treble", "treble" in av, lambda: self.vaihda_avain("treble"), "F5"),
            (60, "Bass", "bass" in av, lambda: self.vaihda_avain("bass"), "F6"),
            (70, "Hands", self.asetukset.kadet, self.vaihda_kadet, "F12"),
            (74, "Chords", self.asetukset.soinnut, self.paina(pygame.K_F7), "F7"),
            (84, f"Ahead {self.asetukset.ennakko}", self.asetukset.ennakko > 0, self.paina(pygame.K_F10), "F10"),
            (96, "Time " + self.asetukset.tahtilaji, self.asetukset.tahtilaji != "auto", self.vaihda_tahtilaji, "Tab"),
            (116, "Colours " + self.savellajivarit, self.savellajivarit != "off", self.vaihda_savellajivarit, "Backspace"),
            (70, "Sound", self.aani.kaytossa, self.paina(pygame.K_F8), "F8"),
            (64, self.aani.laji, False, self.vaihda_aanilaji, "Shift+F8"),
        ]
        for lev, nimi, paalla, toiminto, vihje in napit:
            self.nappi(pygame.Rect(x, y, lev, h), nimi, paalla, toiminto, vihje)
            x += lev + 8
        self.nappi(pygame.Rect(x + 6, y, 132, h),
                   f"{self.asetukset.tempo} BPM" + (" auto" if self.asetukset.autotempo else ""),
                   False, self.paina(pygame.K_HOME), "Up/Down, Home")
        self.nappi(pygame.Rect(LEVEYS - 150, y, 138, h), "Summary", False, self.nayta_yhteenveto, "End")

    def piirra(self):
        r = self.ruutu
        r.fill(TAUSTA)
        self.napit = []
        self.piirra_ylapalkki()
        if self.tila == "stats":
            self.piirra_tilastot() if self.tilastosivu == 0 else self.piirra_matka()
        else:
            alue = pygame.Rect(40, YLAPALKKI + 34, LEVEYS - 80, 380)
            kursori = None
            toisto = None
            if self.tehtava.tila != "note" and self.arvio and not self.arvio.valmis:
                kursori = self.arvio.kohta
            if self.tila == "rhythm" and self.rytmi_kaynnissa:
                nelj = 60000.0 / self.asetukset.tempo
                p = (nyt_ms() - self.rytmi.alku_ms) / nelj
                toisto = p if p >= 0 else None
                if p < 0:
                    jaljella = int(-p / teoria.iskun_pituus(self.tehtava.tahtilaji)) + 1
                    self.iso.render_to(r, (LEVEYS // 2 - 10, YLAPALKKI + 12),
                                       str(min(jaljella, self.iskuja_tahdissa())), KOROSTUS)
            piilossa = frozenset()
            if self.tehtava.tila != "note" and self.asetukset.ennakko and kursori and self.tila != "rhythm":
                # Soitettava nuotti ja sitä seuraavat on jo peitetty: ne piti lukea etukäteen.
                piilossa = frozenset(range(kursori, kursori + self.asetukset.ennakko))
            if self.tehtava.nimi:
                self.teksti.render_to(r, (40, YLAPALKKI + 12), self.tehtava.nimi[:90], TEKSTI)
            elif self.tehtava.kadet:
                self.pieni.render_to(r, (40, YLAPALKKI + 14), "Hands together: " + KASINIMET[self.tehtava.kadet], HIMMEA)
            # Katkelma näyttää ne viivastot, joilla siinä on nuotteja; muuten käytössä olevat avaimet.
            avaimet = self.asetukset.nuottiavaimet
            self.nuotinnus.savellajivarit = self.varit_paalla()
            nt.piirra_tehtava(r, alue, self.nuotinnus, self.tehtava, avaimet, self.varit,
                              kursori, toisto, self.haamut, piilossa)
            self.teksti.render_to(r, (40, 532), self.viesti[:140], TEKSTI)
            self.piirra_tilarivi()
        self.piirra_koskettimisto(pygame.Rect(20, KORKEUS - 150, LEVEYS - 40, 130))
        self.piirra_ilmoitus()
        if self.yhteenveto:
            self.piirra_yhteenveto()

    def piirra_ilmoitus(self):
        """Ilmoitukset näytetään yksi kerrallaan, jonossa."""
        aika = nyt_ms()
        if self.ilmoitukset and self.ilmoitus_loppuu == 0:
            self.ilmoitus_loppuu = aika + self.ilmoitukset[0][1]
        if self.ilmoitukset and aika >= self.ilmoitus_loppuu:
            self.ilmoitukset.pop(0)
            self.ilmoitus_loppuu = aika + self.ilmoitukset[0][1] if self.ilmoitukset else 0
        if not self.ilmoitukset:
            return
        teksti = self.ilmoitukset[0][0]
        r = self.ruutu
        rr = self.teksti.get_rect(teksti)
        laatikko = pygame.Rect(LEVEYS // 2 - rr.width // 2 - 16, YLAPALKKI + 6, rr.width + 32, 34)
        pygame.draw.rect(r, (255, 248, 210), laatikko, border_radius=8)
        pygame.draw.rect(r, (220, 200, 120), laatikko, 1, border_radius=8)
        self.teksti.render_to(r, (laatikko.x + 16, laatikko.y + 9), teksti, TEKSTI)

    def piirra_yhteenveto(self):
        r = self.ruutu
        himmennys = pygame.Surface((LEVEYS, KORKEUS), pygame.SRCALPHA)
        himmennys.fill((247, 245, 239, 215))
        r.blit(himmennys, (0, 0))
        korkeus = 120 + 34 * len(self.yhteenveto)
        laatikko = pygame.Rect(LEVEYS // 2 - 340, KORKEUS // 2 - korkeus // 2 - 40, 680, korkeus)
        pygame.draw.rect(r, (255, 253, 246), laatikko, border_radius=14)
        pygame.draw.rect(r, (200, 190, 150), laatikko, 2, border_radius=14)
        self.iso.render_to(r, (laatikko.x + 32, laatikko.y + 26), "Nice session", TEKSTI)
        y = laatikko.y + 74
        for rivi in self.yhteenveto:
            vari = KULTA if rivi.startswith(("New ", "Biggest", "Hands together:")) or "unlocked" in rivi else TEKSTI
            self.teksti.render_to(r, (laatikko.x + 32, y), rivi[:70], vari)
            y += 34
        self.pieni.render_to(r, (laatikko.x + 32, laatikko.bottom - 30),
                             "Any key: keep going        Esc: quit (progress is saved)", HIMMEA)

    def piirra_tilarivi(self):
        r = self.ruutu
        osuus = self.taito.onnistumisprosentti()
        tasot = [ALUEET[a][self.taito.tasot[a]][0] for a in self.asetukset.nuottiavaimet]
        tiedot = (f"Recent: {osuus * 100:.0f} %    " + "    ".join(tasot) +
                  f"    Keys: {', '.join(self.taito.savellajit()[-6:])}    Rhythm: {RYTMITASOT[self.taito.tasot['rytmi']]}")
        if self.tila == "melody" and self.taito.tasot["rytmi"] + 1 < len(RYTMITASOT):
            tiedot += "  (new rhythms unlock in Rhythm, F3)"     # ajoitusta mitataan vain siellä
        self.pieni.render_to(r, (40, 566), tiedot, HIMMEA)
        heikot = [k for k, _ in self.taito.heikoimmat(5, "nuotti:")]
        if heikot:
            self.pieni.render_to(r, (40, 587), "Practising most: " + ",  ".join(
                f"{teoria.nimi(int(k.split(':')[2]))} ({'T' if 'treble' in k else 'B'})" for k in heikot), HIMMEA)
        avoimet = self.taito.nuottiasiat(list(self.asetukset.nuottiavaimet))
        auki = kappaleet.avoinna(self.katkelmat, self.taito)
        opitut = sum(1 for k in auki if self.opittu(k))
        rivi = (f"Notes mastered: {self.taito.hallussa(avoimet)}/{len(avoimet)}    "
                f"Pieces: {len(auki)} open, {opitut} learned    "
                f"Session: {minuutit(self.paivakirja.kesto_s())}    Best streak: {self.paras_putki}")
        self.pieni.render_to(r, (40, 608), rivi, HIMMEA)
        if self.midi.nimi is None:
            self.pieni.render_to(r, (40, 629),
                                 f"PC keys: Z S X D C… = C{self.nappaimisto.oktaavi - 1},"
                                 f" Q 2 W 3 E… = C{self.nappaimisto.oktaavi}  (Left/Right: octave)", HIMMEA)

    def opittu(self, k) -> bool:
        a = self.taito.asiat.get(k.asia)
        return bool(a and a.n >= 1 and a.oikein >= 0.75)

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

    def asian_nimi(self, k: str) -> str:
        """Taitomallin avain luettavaksi nimeksi."""
        osat = k.split(":")
        if osat[0] == "nuotti":
            return f"{teoria.nimi(int(osat[2]))}  ({osat[1]})"
        if osat[0] == "sointu":
            return teoria.otteen_nimi(teoria.ote(int(osat[3]), osat[4], osat[2]), osat[2])
        if osat[0] == "rytmi":
            return f"Rhythm: {osat[1]}"
        if osat[0] == "kuvio":
            return f"Pattern: {osat[1]}"
        if osat[0] == "kadet":
            return f"Hands: {KASINIMET.get(osat[1], osat[1])}"
        if osat[0] == "tahtilaji":
            return f"Time {osat[1]}"
        return osat[1]

    def palkki(self, x, y, lev, osuus, vari=None):
        r = self.ruutu
        pygame.draw.rect(r, (225, 222, 214), (x, y, lev, 12), border_radius=4)
        pygame.draw.rect(r, vari or self.lampovari_arvo(osuus), (x, y, max(2, lev * osuus), 12), border_radius=4)

    def tilastosivun_valinta(self):
        self.nappi(pygame.Rect(LEVEYS - 250, YLAPALKKI + 14, 100, 28), "Skills", self.tilastosivu == 0,
                   lambda: setattr(self, "tilastosivu", 0))
        self.nappi(pygame.Rect(LEVEYS - 142, YLAPALKKI + 14, 100, 28), "Journey", self.tilastosivu == 1,
                   lambda: setattr(self, "tilastosivu", 1), "F4 again")

    def piirra_tilastot(self):
        r = self.ruutu
        t = self.taito
        RIVI = 23
        Y0 = YLAPALKKI + 20
        self.tilastosivun_valinta()
        # --- 1. sarake: heikoimmat nuotit, otteet, rytmit ja kuviot --------------------------------
        self.iso.render_to(r, (40, Y0), "Weakest", TEKSTI)
        y = Y0 + 38
        heikot = [(k, a) for k, a in t.heikoimmat(80)
                  if k.split(":")[0] in ("nuotti", "sointu", "rytmi", "kuvio", "kadet", "tahtilaji")]
        for k, a in heikot[:17]:
            self.pieni.render_to(r, (40, y), self.asian_nimi(k)[:30], TEKSTI)
            self.palkki(250, y, 110, a.oikein)
            aika = f"  {a.aika_ms / 1000:.1f}s" if k.startswith(("nuotti", "sointu", "kuvio")) else ""
            self.pieni.render_to(r, (368, y), f"{a.oikein * 100:.0f}%{aika}", HIMMEA)
            y += RIVI
        if not heikot:
            self.pieni.render_to(r, (40, y), "Nothing yet. Play a while and come back.", HIMMEA)

        # --- 2. sarake: lukeminen ------------------------------------------------------------------
        x = 470
        self.iso.render_to(r, (x, Y0), "Reading", TEKSTI)
        y = Y0 + 38
        self.pieni.render_to(r, (x, y), "Where you hesitate (time to react)", HIMMEA)
        y += RIVI
        kont = sorted(((k, a) for k, a in t.asiat.items() if k.startswith("konteksti:") and a.n >= 2),
                      key=lambda ka: -ka[1].aika_ms)
        pisin = max((a.aika_ms for _, a in kont), default=1)
        for k, a in kont[:6]:
            self.pieni.render_to(r, (x, y), k.split(":")[1], TEKSTI)
            self.palkki(x + 150, y, 110, a.aika_ms / pisin, (120, 140, 200))
            self.pieni.render_to(r, (x + 268, y), f"{a.aika_ms / 1000:.1f}s  {a.oikein * 100:.0f}%", HIMMEA)
            y += RIVI
        if not kont:
            self.pieni.render_to(r, (x, y), "Play melodies to see this.", HIMMEA)
            y += RIVI
        y += 10
        self.pieni.render_to(r, (x, y), "What kind of mistakes", HIMMEA)
        y += RIVI
        yht = sum(t.virhetyypit.values())
        for tyyppi, n in sorted(t.virhetyypit.items(), key=lambda kv: -kv[1])[:6]:
            self.pieni.render_to(r, (x, y), VIRHENIMI.get(tyyppi, tyyppi), TEKSTI)
            self.palkki(x + 150, y, 110, n / yht, (200, 140, 110))
            self.pieni.render_to(r, (x + 268, y), f"{n / yht * 100:.0f}%  ({n})", HIMMEA)
            y += RIVI
        if not yht:
            self.pieni.render_to(r, (x, y), "No mistakes recorded yet.", HIMMEA)
            y += RIVI
        # Yleisin yksittäinen sekaannus
        if t.sekaannukset:
            k, n = max(t.sekaannukset.items(), key=lambda kv: kv[1])
            av, tav, soi = k.split(":")
            if n >= 2:
                self.pieni.render_to(r, (x, y + 4), f"Most often: {teoria.nimi(int(tav))} ({av}) played as "
                                                    f"{teoria.nimi(int(soi))}, {n} times", TEKSTI)

        # --- 3. sarake: eteneminen ja ajoitus ----------------------------------------------------
        x = 900
        self.iso.render_to(r, (x, Y0 + 30), "Progress", TEKSTI)
        rivit = [ALUEET[a][t.tasot[a]][0] for a in ("treble", "bass")]
        rivit += [f"Keys: {', '.join(t.savellajit()[-7:])}",
                  f"Rhythm: {RYTMITASOT[t.tasot['rytmi']]}",
                  f"Time signatures: {', '.join(t.tahtilajit())}",
                  f"Hands together: {KASINIMET[KASITYYPIT[t.tasot['kadet']]]}",
                  f"Exercises done: {t.kierros}",
                  f"Recent success: {t.onnistumisprosentti() * 100:.0f} %  (target 80 %)"]
        y = Y0 + 68
        for rivi in rivit:
            self.pieni.render_to(r, (x, y), rivi, TEKSTI)
            y += RIVI
        y += 10
        self.iso.render_to(r, (x, y), "Timing", TEKSTI)
        y += 38
        if len(t.ajoitus) >= 8:
            ka, haj = keskiarvo_ja_hajonta(t.ajoitus)
            suunta = "you tend to rush" if ka < -30 else "you tend to drag" if ka > 30 else "well centred"
            self.pieni.render_to(r, (x, y), f"On the beat: {ka:+.0f} ms on average ({suunta})", TEKSTI)
            self.pieni.render_to(r, (x, y + RIVI), f"Evenness: spread {haj:.0f} ms", TEKSTI)
            # Pieni jakaumakuva: -250..+250 ms
            ky = y + 2 * RIVI + 34
            pygame.draw.line(r, (200, 198, 190), (x, ky), (x + 300, ky), 1)
            pygame.draw.line(r, HIMMEA, (x + 150, ky - 34), (x + 150, ky + 4), 1)
            lokerot = [0] * 20
            for v in t.ajoitus:
                lokerot[max(0, min(19, int((v + 250) // 25)))] += 1
            suurin = max(lokerot)
            for i, n in enumerate(lokerot):
                if n:
                    h = 32 * n / suurin
                    pygame.draw.rect(r, (120, 140, 200), (x + i * 15 + 1, ky - h, 13, h))
            self.pieni.render_to(r, (x, ky + 8), "early", HIMMEA)
            self.pieni.render_to(r, (x + 268, ky + 8), "late", HIMMEA)
            y = ky + 30
        else:
            self.pieni.render_to(r, (x, y), "Play Rhythm exercises to see this.", HIMMEA)
            y += RIVI
        if len(t.sointuhajonta) >= 3:
            med = sorted(t.sointuhajonta)[len(t.sointuhajonta) // 2]
            self.pieni.render_to(r, (x, y), f"Chords land together within {med} ms", TEKSTI)
            self.pieni.render_to(r, (x, y + 18), "(concert pianists: median 15 ms, 99 % under 55 ms)", HIMMEA)
            y += 2 * RIVI
        enn = [(k, a) for k, a in t.asiat.items() if k.startswith("ennakko:") and a.n]
        if enn:
            self.pieni.render_to(r, (x, y), "Read ahead: " + ",  ".join(
                f"{k.split(':')[1]} hidden {a.oikein * 100:.0f}%" for k, a in sorted(enn)), TEKSTI)
        self.pieni.render_to(r, (40, KORKEUS - 172), "Keyboard colours: how well each note is going (red -> green).",
                             HIMMEA)

    def piirra_matka(self):
        """Tilastojen toinen sivu: harjoittelupäivät, katkelmat, ennätykset ja unohtumassa olevat."""
        r = self.ruutu
        t = self.taito
        nyt = time.time()
        RIVI = 23
        Y0 = YLAPALKKI + 20
        self.tilastosivun_valinta()
        # --- 1. sarake: päivät ---------------------------------------------------------------------
        x = 40
        self.iso.render_to(r, (x, Y0), "Practice", TEKSTI)
        y = Y0 + 38
        paivat = self.paivakirja.viime_paivat(nyt, 14)
        self.pieni.render_to(r, (x, y), "Exercises per day, last two weeks", HIMMEA)
        pohja = y + 104
        suurin = max(max(paivat), edistyminen.PAIVAN_MINIMI)
        for i, n in enumerate(paivat):
            h = 78 * n / suurin
            vari = nt.OIKEIN if n >= edistyminen.PAIVAN_MINIMI else (170, 185, 215) if n else (225, 222, 214)
            pygame.draw.rect(r, vari, (x + i * 26, pohja - max(h, 3), 20, max(h, 3)), border_radius=3)
        self.pieni.render_to(r, (x, pohja + 8), "14 days ago", HIMMEA)
        self.pieni.render_to(r, (x + 13 * 26 - 14, pohja + 8), "today", HIMMEA)
        y = pohja + 40
        viikko = sum(self.paivakirja.viikon_paivat(nyt))
        yhteensa_s = sum(s["loppu"] - s["alku"] for s in self.paivakirja.sessiot)
        avoimet = t.nuottiasiat(["treble", "bass"])
        for rivi in (f"This week: {viikko} of {edistyminen.VIIKKOTAVOITE} practice days",
                     f"Practice days in all: {self.paivakirja.harjoituspaivia()}",
                     f"Time practised: {int(yhteensa_s // 3600)} h {int(yhteensa_s % 3600 // 60)} min",
                     f"Exercises done: {t.kierros}",
                     f"Notes mastered: {t.hallussa(avoimet)} / {len(avoimet)}",
                     f"Best streak: {self.paras_putki}"):
            self.pieni.render_to(r, (x, y), rivi, TEKSTI)
            y += RIVI
        s = seuraava_laji(t.kierros)
        self.pieni.render_to(r, (x, y + 6), f"Sounds: {', '.join(avoimet_lajit(t.kierros))}", HIMMEA)
        if s:
            self.pieni.render_to(r, (x, y + 6 + RIVI), f"Next sound: {s[0]} at {s[1]} exercises", HIMMEA)

        # --- 2. sarake: katkelmat ------------------------------------------------------------------
        x = 470
        auki = kappaleet.avoinna(self.katkelmat, t)
        opitut = [k for k in auki if self.opittu(k)]
        self.iso.render_to(r, (x, Y0), "Pieces", TEKSTI)
        y = Y0 + 38
        self.pieni.render_to(r, (x, y), f"{len(auki)} open, {len(opitut)} learned (gold), "
                                        f"{len(self.katkelmat)} in all", HIMMEA)
        y += RIVI
        # Opitut ensin, sitten soitetut, sitten uudet; lista mahtuu ruudulle.
        jarjestys = sorted(auki, key=lambda k: (not self.opittu(k), k.asia not in t.asiat, k.rytmitaso, k.pisteet))
        for k in jarjestys[:15]:
            a = t.asiat.get(k.asia)
            # Opittu = kultainen piste, soitettu = harmaa piste, vielä soittamaton = "new".
            if a:
                pygame.draw.circle(r, KULTA if self.opittu(k) else (190, 188, 180), (x + 8, y + 6), 5)
            else:
                self.pieni.render_to(r, (x, y), "new", KOROSTUS)
            self.pieni.render_to(r, (x + 34, y), k.otsikko[:46], TEKSTI)
            y += RIVI
        if len(auki) > 15:
            self.pieni.render_to(r, (x + 34, y), f"… and {len(auki) - 15} more", HIMMEA)

        # --- 3. sarake: ennätykset ja unohtumassa olevat -----------------------------------------
        x = 900
        self.iso.render_to(r, (x, Y0 + 30), "Fastest notes", TEKSTI)
        y = Y0 + 68
        nopeat = sorted(((k, a) for k, a in t.asiat.items() if k.startswith("nuotti:") and a.paras_ms and a.n >= 5),
                        key=lambda ka: ka[1].paras_ms)
        for k, a in nopeat[:5]:
            self.pieni.render_to(r, (x, y), self.asian_nimi(k), TEKSTI)
            self.pieni.render_to(r, (x + 150, y), f"{a.paras_ms / 1000:.2f} s", KULTA)
            y += RIVI
        if not nopeat:
            self.pieni.render_to(r, (x, y), "Play a while to set your first records.", HIMMEA)
            y += RIVI
        y += 14
        self.iso.render_to(r, (x, y), "Fading", TEKSTI)
        y += 38
        self.pieni.render_to(r, (x, y), "Learned things you have not seen for a while", HIMMEA)
        y += RIVI
        unohtuvat = sorted(((a.muistissa(nyt), k) for k, a in t.asiat.items()
                            if k.startswith(("nuotti:", "sointu:")) and a.n >= 3 and a.oikein >= 0.7))
        for muisti, k in unohtuvat[:6]:
            if muisti > 0.85:
                break
            self.pieni.render_to(r, (x, y), self.asian_nimi(k)[:24], TEKSTI)
            self.palkki(x + 190, y, 100, muisti, (120, 140, 200))
            y += RIVI
        if not unohtuvat or unohtuvat[0][0] > 0.85:
            self.pieni.render_to(r, (x, y), "Nothing is fading right now.", HIMMEA)
        self.pieni.render_to(r, (40, KORKEUS - 172), "Keyboard colours: how well each note is going (red -> green).",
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
            if self.yhteenveto:
                self.yhteenveto = None
                return True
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
