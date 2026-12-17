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
