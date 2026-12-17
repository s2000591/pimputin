"""Ohjelman oma alkeellinen pimputusääni ja metronomi.

Äänet syntetisoidaan itse (ei äänitiedostoja): pehmeä sävy, jossa on perustaajuus ja vähän
harmonisia, sekä nopea alku ja hiipuva loppu. Äänet lasketaan kerran ja pidetään muistissa.
"""
import array
import math
import threading

import pygame

NAYTETAAJUUS = 44100

# Pimputusäänen sointivärit: nimi -> (harmonisten voimakkuudet, hiipumisnopeus, avautuu kun
# harjoituksia on tehty näin monta). Uudet äänet ovat pieniä palkintoja matkan varrella.
LAJIT = {
    "Soft": ((1.0, 0.35, 0.12), 4.0, 0),
    "Bell": ((1.0, 0.0, 0.45, 0.0, 0.2, 0.0, 0.1), 5.5, 60),
    "Organ": ((1.0, 0.7, 0.45, 0.3, 0.15), 1.6, 150),
    "Chip": ((1.0, 0.0, 1 / 3, 0.0, 1 / 5, 0.0, 1 / 7), 3.0, 300),      # kanttiaaltomainen
    "Glass": ((1.0, 0.08, 0.04, 0.3, 0.0, 0.12), 7.0, 500),
}


def avoimet_lajit(harjoituksia: int) -> list:
    return [nimi for nimi, (_, _, raja) in LAJIT.items() if harjoituksia >= raja]


def seuraava_laji(harjoituksia: int):
    """Seuraavaksi avautuva sointiväri: (nimi, raja) tai None."""
    for nimi, (_, _, raja) in LAJIT.items():
        if harjoituksia < raja:
            return nimi, raja
    return None


def taajuus(midi: int) -> float:
    return 440.0 * 2 ** ((midi - 69) / 12)


class Aani:
    def __init__(self):
        self.kaytossa = True
        self.toimii = False
        self.laji = "Soft"
        self._savelet: dict = {}
        self._naksut: dict = {}
        self._merkit: dict = {}
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(NAYTETAAJUUS, -16, 1, 256)   # pieni puskuri = pieni viive
            pygame.mixer.set_num_channels(24)
            self.toimii = True
        except pygame.error:
            self.toimii = False   # ei äänilaitetta: ohjelma toimii silti hiljaa
        if self.toimii:
            # Äänet lasketaan taustalla valmiiksi, ettei ensimmäinen painallus viivästy.
            threading.Thread(target=self._esilaske, daemon=True).start()

    def _esilaske(self):
        import os
        if os.environ.get("SDL_AUDIODRIVER") == "dummy":
            return                          # testeissä ja kuvakaappauksissa ei ole äänilaitetta
        laji = self.laji
        try:
            self._esilaske_savelet(laji)
        except pygame.error:
            pass                            # ohjelma suljettiin kesken laskennan

    def _esilaske_savelet(self, laji):
        for p in (True, False):
            self._naksu(p)
        # Keskeltä ulospäin: tavallisimmat sävelet ovat valmiina ensin.
        for midi in sorted(range(36, 97), key=lambda n: abs(n - 62)):
            if self.laji != laji:
                return                      # sointiväri vaihtui kesken: uusi säie hoitaa loput
            self._savel(midi)

    def vaihda_laji(self, nimi: str):
        """Vaihtaa pimputusäänen sointivärin. Sävelet lasketaan uudestaan taustalla."""
        if nimi not in LAJIT or nimi == self.laji:
            return
        self.laji = nimi
        self._savelet = {}
        if self.toimii:
            threading.Thread(target=self._esilaske, daemon=True).start()

    def _savel(self, midi):
        savelet, laji = self._savelet, self.laji
        if midi not in savelet:
            harmoniset, hiipuminen, _ = LAJIT[laji]
            savelet[midi] = self._syntetisoi(taajuus(midi), 1.2, 0.35, harmoniset, hiipuminen)
        return savelet[midi]

    def pling(self, porras: int):
        """Pieni kirkas merkkiääni onnistumisputkesta. Sävel nousee portaittain (pentatoninen)."""
        if not (self.kaytossa and self.toimii):
            return
        porras = min(porras, 7)
        if porras not in self._merkit:
            midi = 84 + [0, 2, 4, 7, 9, 12, 14, 16][porras]
            self._merkit[porras] = self._syntetisoi(taajuus(midi), 0.3, 0.16, (1.0, 0.25), hiipuminen=13.0)
        self._merkit[porras].play()

    def fanfaari(self):
        """Kolmen sävelen nousu, kun jotain uutta avautuu."""
        if not (self.kaytossa and self.toimii):
            return
        if "fanfaari" not in self._merkit:
            data = array.array("h")
            for i, midi in enumerate((84, 88, 91)):
                osa = array.array("h")
                osa.frombytes(self._syntetisoi(taajuus(midi), 0.45 if i == 2 else 0.11, 0.2, (1.0, 0.3),
                                               hiipuminen=7.0).get_raw())
                data.extend(osa)
            self._merkit["fanfaari"] = pygame.mixer.Sound(buffer=data.tobytes())
        self._merkit["fanfaari"].play()

    def _naksu(self, painollinen):
        if painollinen not in self._naksut:
            f = 1760.0 if painollinen else 1320.0
            self._naksut[painollinen] = self._syntetisoi(f, 0.05, 0.5, (1.0,), hiipuminen=60.0)
        return self._naksut[painollinen]

    def _syntetisoi(self, f: float, kesto: float, voimakkuus: float, harmoniset=(1.0, 0.35, 0.12),
                    hiipuminen: float = 4.0) -> pygame.mixer.Sound:
        n = int(NAYTETAAJUUS * kesto)
        data = array.array("h")
        isku = int(NAYTETAAJUUS * 0.004)       # 4 ms nousu, ettei naksahda
        summa = sum(harmoniset)
        for i in range(n):
            t = i / NAYTETAAJUUS
            arvo = sum(a * math.sin(2 * math.pi * f * (k + 1) * t) for k, a in enumerate(harmoniset)) / summa
            verho = min(1.0, i / isku) * math.exp(-hiipuminen * t)
            if i > n - 200:                       # lopun pehmeä häivytys
                verho *= (n - i) / 200
            data.append(int(arvo * verho * voimakkuus * 32767))
        return pygame.mixer.Sound(buffer=data.tobytes())

    def soita(self, midi: int):
        if not (self.kaytossa and self.toimii):
            return
        self._savel(midi).play()

    def naksu(self, painollinen: bool):
        """Metronomin naksutus. Soi, vaikka pimputusääni olisi pois (metronomi on oma asiansa)."""
        if not self.toimii:
            return
        self._naksu(painollinen).play()
