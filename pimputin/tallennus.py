"""Edistymisen ja asetusten tallennus JSON-tiedostoon käyttäjän sovelluskansioon."""
import json
import os
import sys
from pathlib import Path

VERSIO = 1


def kansio() -> Path:
    """Windowsissa %APPDATA%\\Pimputin, muualla ~/.local/share/pimputin."""
    if sys.platform == "win32":
        pohja = Path(os.environ.get("APPDATA", Path.home()))
        return pohja / "Pimputin"
    return Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share")) / "pimputin"


def lataa(polku: Path) -> dict:
    """Lukee tiedoston. Rikkinäinen tiedosto siirretään talteen, eikä sitä ylikirjoiteta huomaamatta."""
    if not polku.exists():
        return {}
    try:
        d = json.loads(polku.read_text(encoding="utf-8"))
        if not isinstance(d, dict):
            raise ValueError("not an object")
        return d
    except (ValueError, OSError):
        varalla = polku.with_name(polku.stem + "-broken" + polku.suffix)
        try:
            polku.replace(varalla)
        except OSError:
            pass
        return {}


def tallenna(polku: Path, data: dict):
    """Kirjoittaa ensin väliaikaistiedostoon ja vaihtaa sen paikalleen, jottei kesken jäänyt
    kirjoitus riko vanhaa tiedostoa."""
    polku.parent.mkdir(parents=True, exist_ok=True)
    data = dict(data, versio=VERSIO)
    tmp = polku.with_suffix(polku.suffix + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(polku)


def lisaa_lokiin(polku: Path, rivit: list):
    """Lisää tapahtumat lokin loppuun, yksi JSON-rivi per yritys.

    Loki on raaka historia: siihen vain lisätään, eikä sitä koskaan kirjoiteta uudestaan. Kun
    taitomallin laskentaa muutetaan, koko historia voidaan laskea lokista uudestaan
    (ks. lue_loki ja docs/motivaatio.md). Lokin puuttuminen tai kirjoitusvirhe ei estä harjoittelua.
    """
    if not rivit:
        return
    try:
        polku.parent.mkdir(parents=True, exist_ok=True)
        with open(polku, "a", encoding="utf-8") as f:
            for r in rivit:
                f.write(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n")
    except OSError:
        pass


def lue_loki(polku: Path) -> list:
    """Lukee lokin. Rikkinäiset rivit (esim. kesken jäänyt kirjoitus) ohitetaan."""
    tulos = []
    try:
        with open(polku, encoding="utf-8") as f:
            for rivi in f:
                try:
                    tulos.append(json.loads(rivi))
                except ValueError:
                    continue
    except OSError:
        pass
    return tulos
