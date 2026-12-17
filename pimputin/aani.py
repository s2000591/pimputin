"""Ohjelman oma alkeellinen pimputusääni ja metronomi.

Äänet syntetisoidaan itse (ei äänitiedostoja): pehmeä sävy, jossa on perustaajuus ja vähän
harmonisia, sekä nopea alku ja hiipuva loppu. Äänet lasketaan kerran ja pidetään muistissa.
"""
import array
import math
import threading

import pygame

NAYTETAAJUUS = 44100


def taajuus(midi: int) -> float:
    return 440.0 * 2 ** ((midi - 69) / 12)


class Aani:
    def __init__(self):
        self.kaytossa = True
        self.toimii = False
        self._savelet: dict = {}
        self._naksut: dict = {}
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
        for p in (True, False):
            self._naksu(p)
        for midi in range(36, 97):
            self._savel(midi)

    def _savel(self, midi):
        if midi not in self._savelet:
            self._savelet[midi] = self._syntetisoi(taajuus(midi), 1.2, 0.35)
        return self._savelet[midi]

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
