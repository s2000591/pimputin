"""Syöte: MIDI-koskettimisto (mido + python-rtmidi) ja varalla tietokoneen näppäimistö.

MIDI-viestit tulevat taustasäikeestä jonoon aikaleiman kanssa, jotta ajoitus on tarkka eikä
riipu ruudunpäivityksestä.
"""
import queue
import time

import pygame

try:
    import mido
except ImportError:      # ohjelma toimii myös ilman midoa (näppäimistöllä)
    mido = None


def nyt_ms() -> float:
    """Yhteinen kello kaikelle ajoitukselle."""
    return time.perf_counter() * 1000.0


class Midi:
    def __init__(self):
        self.jono: queue.Queue = queue.Queue()
        self.portti = None
        self.nimi: str | None = None
        self.virhe: str | None = None

    def laitteet(self) -> list:
        if mido is None:
            return []
        try:
            return mido.get_input_names()
        except Exception as e:          # backend puuttuu tms.
            self.virhe = str(e)
            return []

    def avaa(self, nimi: str | None):
        self.sulje()
        if not nimi or mido is None:
            return
        try:
            self.portti = mido.open_input(nimi, callback=self._viesti)
            self.nimi = nimi
            self.virhe = None
        except Exception as e:
            self.virhe = str(e)
            self.portti = None
            self.nimi = None

    def sulje(self):
        if self.portti is not None:
            try:
                self.portti.close()
            except Exception:
                pass
        self.portti = None
        self.nimi = None

    def _viesti(self, viesti):
        # Ajetaan MIDI-säikeessä: vain jonoon, ei mitään muuta.
        t = nyt_ms()
        if viesti.type == "note_on" and viesti.velocity > 0:
            self.jono.put(("alas", viesti.note, t))
        elif viesti.type in ("note_off", "note_on"):
            self.jono.put(("ylos", viesti.note, t))

    def tapahtumat(self) -> list:
        tulos = []
        while True:
            try:
                tulos.append(self.jono.get_nowait())
            except queue.Empty:
                return tulos


# Tietokoneen näppäimistö trackerien tapaan: alarivi Z S X D C … ja ylärivi Q 2 W 3 E …
ALARIVI = ["z", "s", "x", "d", "c", "v", "g", "b", "h", "n", "j", "m", ","]
YLARIVI = ["q", "2", "w", "3", "e", "r", "5", "t", "6", "y", "7", "u", "i", "9", "o", "0", "p"]


class Nappaimisto:
    def __init__(self):
        self.oktaavi = 4          # ylärivin Q = C4 (60), alarivin Z = C3

    def savel(self, tapahtuma) -> int | None:
        nimi = pygame.key.name(tapahtuma.key)
        pohja = (self.oktaavi + 1) * 12
        if nimi in YLARIVI:
            return pohja + YLARIVI.index(nimi)
        if nimi in ALARIVI:
            return pohja - 12 + ALARIVI.index(nimi)
        return None
