"""Soiton vertaaminen tehtävään.

Arvioijat saavat MIDI-tapahtumia (sävel alas / ylös) ajan kanssa millisekunteina ja kertovat,
mikä meni oikein ja mikä väärin. Ne eivät tiedä mitään pygamesta.
"""
from dataclasses import dataclass, field

# Soinnun sävelten pitää alkaa tämän ajan sisällä toisistaan, jotta ne lasketaan samaksi soinnuksi.
SOINTUIKKUNA_MS = 150


@dataclass
class Tulos:
    """Yhden tapahtuman tulos."""
    indeksi: int
    oikein: bool
    soitetut: tuple = ()
    aika_ms: float | None = None      # reaktioaika (note/melody) tai ajoitusvirhe (rhythm)
    ajoitus: str | None = None        # rhythm: "early", "ok", "late", "miss"
    ratkesi: bool = False             # note/melody: kohta soitettiin oikein ja kohdistin siirtyi
    hajonta_ms: float | None = None   # soinnun äänten alkujen ero


class OdottavaArvio:
    """Note- ja Melody-tila: kohdistin odottaa, kunnes kohta soitetaan.

    Väärä sävel kirjataan virheeksi, ja sama kohta odottaa edelleen oikeaa vastausta.
    Kohta lasketaan onnistuneeksi vain, jos se meni oikein ensimmäisellä yrityksellä.
    """

    def __init__(self, tehtava, alku_ms: float):
        self.tehtava = tehtava
        self.kohta = 0
        self.kohta_alkoi = alku_ms
        self.painetut: dict = {}       # sävel -> painallushetki
        self.virhe_tassa = False
        self.tulokset: list = []

    @property
    def valmis(self) -> bool:
        return self.kohta >= len(self.tehtava.tapahtumat)

    def nuotti_alas(self, savel: int, aika_ms: float) -> Tulos | None:
        """Palauttaa tuloksen, kun kohta ratkeaa (oikein tai ensimmäinen virhe)."""
        if self.valmis:
            return None
        tavoite = set(self.tehtava.tapahtumat[self.kohta].savelet)
        # Unohdetaan vanhat painallukset sointuikkunan ulkopuolelta.
        self.painetut = {s: t for s, t in self.painetut.items() if aika_ms - t <= SOINTUIKKUNA_MS}
        self.painetut[savel] = aika_ms
        if savel not in tavoite:
            self.painetut.pop(savel, None)
            if not self.virhe_tassa:
                self.virhe_tassa = True
                t = Tulos(self.kohta, False, (savel,), aika_ms - self.kohta_alkoi)
                self.tulokset.append(t)
                return t
            return Tulos(self.kohta, False, (savel,))
        if tavoite <= set(self.painetut):
            ajat = [self.painetut[x] for x in tavoite]
            hajonta = max(ajat) - min(ajat) if len(ajat) > 1 else None
            t = Tulos(self.kohta, not self.virhe_tassa, tuple(sorted(tavoite)), aika_ms - self.kohta_alkoi,
                      ratkesi=True, hajonta_ms=hajonta)
            if not self.virhe_tassa:
                self.tulokset.append(t)
            self.kohta += 1
            self.kohta_alkoi = aika_ms
            self.painetut = {}
            self.virhe_tassa = False
            return t
        return None

    def nuotti_ylos(self, savel: int, aika_ms: float):
        pass


# Ajoitusrajat rytmitilassa (millisekunteina).
OK_MS = 90
LIKI_MS = 220


class RytmiArvio:
    """Rhythm-tila: jokaisella kohdalla on odotettu soittohetki metronomin mukaan.

    Kohdassa voi olla useita säveliä (sointu tai kaksi kättä). Ajoitus mitataan ensimmäisestä
    osuneesta sävelestä, ja kohta on oikein vasta, kun kaikki sen sävelet on soitettu.
    """

    def __init__(self, tehtava, tempo: int, alku_ms: float):
        self.tehtava = tehtava
        self.isku_ms = 60000.0 / tempo   # neljäsosan pituus
        self.alku_ms = alku_ms           # ensimmäisen nuotin hetki (laskutahdin jälkeen)
        self.tulokset: dict = {}         # indeksi -> Tulos
        self.ylimaaraiset: list = []

    def odotettu(self, i: int) -> float:
        return self.alku_ms + self.tehtava.tapahtumat[i].alku * self.isku_ms

    def loppu_ms(self) -> float:
        return self.alku_ms + self.tehtava.iskuja * self.isku_ms

    def nuotti_alas(self, savel: int, aika_ms: float) -> Tulos | None:
        tap = self.tehtava.tapahtumat
        # Kesken oleva monen sävelen kohta: täydennetään sitä, jos sävel kuuluu siihen.
        for i, t in self.tulokset.items():
            if (len(tap[i].savelet) > 1 and savel in tap[i].savelet and savel not in t.soitetut
                    and abs(aika_ms - self.odotettu(i)) <= LIKI_MS * 1.5):
                t.soitetut += (savel,)
                t.oikein = set(tap[i].savelet) <= set(t.soitetut) and t.ajoitus != "miss"
                return t
        # Lähin vielä arvioimaton kohta, jonka ikkunaan painallus osuu.
        paras, ero = None, None
        for i in range(len(tap)):
            if i in self.tulokset:
                continue
            e = aika_ms - self.odotettu(i)
            if abs(e) <= LIKI_MS * 1.5 and (ero is None or abs(e) < abs(ero)):
                paras, ero = i, e
        if paras is None:
            self.ylimaaraiset.append((savel, aika_ms))
            return None
        if abs(ero) <= OK_MS:
            ajoitus = "ok"
        elif abs(ero) <= LIKI_MS:
            ajoitus = "early" if ero < 0 else "late"
        else:
            ajoitus = "miss"
        kaikki = set(tap[paras].savelet) <= {savel}
        t = Tulos(paras, kaikki and ajoitus != "miss", (savel,), ero, ajoitus)
        self.tulokset[paras] = t
        return t

    def nuotti_ylos(self, savel: int, aika_ms: float):
        pass

    def paata(self, aika_ms: float) -> list:
        """Merkitsee ohitetut kohdat soittamattomiksi. Palauttaa uudet tulokset."""
        uudet = []
        for i in range(len(self.tehtava.tapahtumat)):
            if i not in self.tulokset and aika_ms - self.odotettu(i) > LIKI_MS * 1.5:
                t = Tulos(i, False, (), None, "miss")
                self.tulokset[i] = t
                uudet.append(t)
        return uudet

    @property
    def valmis(self) -> bool:
        return len(self.tulokset) == len(self.tehtava.tapahtumat)
