"""Kehitystyökalu: vertaa nykyistä sääntögeneraattoria ja GiantMIDI-tilastoista opittua (Markov).
python tests/giant_demo.py <kuva.png>   Ei muuta itse ohjelmaa."""
import os, sys, json, random
from pathlib import Path
os.environ.setdefault("SDL_VIDEODRIVER", "dummy"); os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import pygame, pygame.freetype
from pimputin import generaattori, teoria
from pimputin.generaattori import Tapahtuma, Tehtava, Asetukset, _tahdin_rytmi
from pimputin.taito import Taito
from pimputin.nakyma import nuotinnus as nt

D = json.loads((Path(__file__).resolve().parent.parent / "pimputin/data/giantmidi.json").read_text())

def opittu(taso, avain, laji, alin, ylin, arvot, tahdit, rng, linja="mel"):
    t = D["tasot"][taso][linja]; ask = D["askeleet"]
    savelet = teoria.savellajin_savelet(laji, alin, ylin); idx = {n: i for i, n in enumerate(savelet)}
    kestot = [k for b in range(tahdit) for k in _tahdin_rytmi(arvot, rng, b == tahdit - 1)]
    perus = teoria.perussavel_pc(laji); keski = (alin + ylin) // 2
    loppu = min((n for n in savelet if n % 12 == perus), key=lambda n: abs(n - keski))
    nyky = min((n for n in savelet if n % 12 in {perus, (perus + 4) % 12, (perus + 7) % 12}), key=lambda n: abs(n - keski))
    mel, ed = [nyky], None
    for i in range(1, len(kestot)):
        if i == len(kestot) - 1: mel.append(loppu); break
        jalj = len(kestot) - 1 - i
        p = t["alku"] if ed is None else t["siirtyma"][ed + 8]
        ehd, w = [], []
        for s, pr in zip(ask, p):
            j = idx[nyky] + s
            if 0 <= j < len(savelet) and abs(j - idx[loppu]) <= 2 * jalj and pr > 0:
                ehd.append(s); w.append(pr)
        s = rng.choices(ehd, weights=w)[0] if ehd else 0
        nyky = savelet[idx[nyky] + s]; mel.append(nyky); ed = s
    tap, aika = [], 0.0
    for n, k in zip(mel, kestot):
        tap.append(Tapahtuma(aika, k, (n,), "x")); aika += k
    return Tehtava("melody", avain, laji, tap, tahdit)

pygame.init()
W, H = 1280, 1000
s = pygame.Surface((W, H)); s.fill((247, 245, 239))
f = pygame.freetype.Font(None, 17); n = nt.Nuotinnus(12)
rng = random.Random(11); taito = Taito(); taito.tasot["rytmi"] = 2
rivit = [("Now: rule-based generator", lambda: generaattori.melodiatehtava(taito, Asetukset(("treble",)), rng), ("treble",)),
         ("Learned, level 1 (easiest fifth of GiantMIDI): treble melody", lambda: opittu(0, "treble", "C", 60, 81, [2.0, 1.0, 0.5], 4, rng), ("treble",)),
         ("Learned, level 3", lambda: opittu(2, "treble", "G", 60, 81, [2.0, 1.0, 0.5], 4, rng), ("treble",)),
         ("Learned, level 5 (hardest fifth)", lambda: opittu(4, "treble", "D", 57, 84, [2.0, 1.0, 0.5], 4, rng), ("treble",)),
         ("Learned bass line, level 1 (fourths, fifths and octaves like a real left hand)", lambda: opittu(0, "bass", "C", 40, 60, [2.0, 1.0], 4, rng, "bas"), ("bass",)),
         ("Learned bass line, level 4", lambda: opittu(3, "bass", "F", 36, 62, [2.0, 1.0, 0.5], 4, rng, "bas"), ("bass",))]
taito.tasot["treble"] = 1
for i, (ots, gen, av) in enumerate(rivit):
    y = 10 + i * 164
    f.render_to(s, (30, y), ots, (40, 40, 48))
    nt.piirra_tehtava(s, pygame.Rect(20, y + 14, W - 40, 150), n, gen(), av, {})
pygame.image.save(s, sys.argv[1] if len(sys.argv) > 1 else "giant_demo.png")
