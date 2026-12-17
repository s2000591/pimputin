"""Poimii helpoimmista PDMX-pianokappaleista lyhyitä oikeita katkelmia harjoituksiksi.

Käyttö:
    python katkelmat.py tasot.jsonl PURETTU_KANSIO ../../pimputin/data/pdmx_katkelmat.json

Katkelma on kappaleen alku: 4 tai 8 täyttä tahtia molemmilla käsillä. Mukaan otetaan vain selkeät
tapaukset: yksi tahtilaji ja sävellaji, ei kohotahtia, ei trioleja, enintään kahdeksasosia tai
kuudestoistaosia, enintään kolme ääntä kädessä. Sidotut nuotit yhdistetään yhdeksi pitkäksi.

Tekijänoikeus: PDMX:n lisenssitieto (public domain / CC0) on MuseScore-lataajan oma ilmoitus, ja
joukossa on selvästi suojattuja nykykappaleita. Siksi katkelmiin kelpaavat vain säveltäjät, jotka
ovat kuolleet yli 70 vuotta sitten (lista alla). Tilastoihin (kooste.py) tämä rajaus ei vaikuta.
"""
import json
import sys
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))   # analyysi.py on samassa kansiossa
import analyysi  # noqa: E402

ASKELNIMET = "CDEFGAB"
LUONNOLLINEN = [0, 2, 4, 5, 7, 9, 11]
TAHTILAJIT = {"4/4", "3/4", "2/4", "6/8"}
ENINTAAN = 400
# Säveltäjät, joiden teokset ovat varmasti vapaita (kuollut ennen vuotta 1950). Haetaan sukunimellä.
VAPAAT = ["bach", "mozart", "beethoven", "haydn", "handel", "händel", "haendel", "czerny", "clementi",
          "schumann", "schubert", "chopin", "burgmüller", "burgmuller", "tchaikovsky", "tschaikowsky",
          "diabelli", "kuhlau", "köhler", "kohler", "beyer", "gurlitt", "duvernoy", "türk", "turk",
          "scarlatti", "telemann", "purcell", "couperin", "rameau", "mendelssohn", "brahms", "grieg",
          "liszt", "satie", "debussy", "pachelbel", "vivaldi", "corelli", "dussek", "hummel", "heller",
          "bertini", "berens", "lemoine", "streabbog", "reinecke", "krieger", "petzold", "hook",
          "attwood", "dandrieu", "hässler", "weber", "offenbach", "strauss", "verdi", "bizet", "dvořák",
          "dvorak", "mussorgsky", "joplin", "foster", "sor", "carulli", "giuliani", "byrd", "praetorius"]


def nimi(n) -> str:
    """Nuotin nimi etumerkkeineen, esim. F#4 tai Bb3 (kirjoitusasu säilyy, toisin kuin MIDI-numerossa)."""
    askel, oktaavi = n.paikka % 7, n.paikka // 7
    muunnos = n.midi - ((oktaavi + 1) * 12 + LUONNOLLINEN[askel])
    return ASKELNIMET[askel] + {0: "", 1: "#", -1: "b", 2: "##", -2: "bb"}.get(muunnos, "?") + str(oktaavi)


def katkelma(polku: Path, tahteja: int) -> dict | None:
    juuri = analyysi.lue_xml(polku)
    osat = juuri.findall("part")
    tila = {"savellajit": [], "avaimet": {1: "G", 2: "F"}, "edellinen_kesto": 0}
    if len(osat) != 1:
        return None
    tahdit = analyysi.lue_osa(osat[0], 0, tila)[:tahteja]
    if len(tahdit) < tahteja or any(t[2] for t in tahdit):
        return None   # liian lyhyt, kohotahti tai vajaa tahti
    if len({t[0] for t in tahdit}) != 1 or len({t[4] for t in tahdit}) != 1:
        return None
    tahtilaji, kvintit = tahdit[0][0], tahdit[0][4]
    kadet = {1: [], 2: []}
    alku_nelj = Fraction(0)
    for _, jako, _, nuotit, _ in tahdit:
        for v in (1, 2):
            ryhmat = {}
            for n in nuotit.get(v, []):
                if n.tupletti:
                    return None
                a, k = alku_nelj + Fraction(n.alku, jako), Fraction(n.kesto, jako)
                if (a * 4).denominator != 1 or (k * 4).denominator != 1:
                    return None   # hienompi kuin kuudestoistaosa
                if not n.isku:
                    # Sidottu nuotti: pidennetään samaa säveltä, joka päättyy tähän kohtaan.
                    for tapahtuma in reversed(kadet[v]):
                        if tapahtuma[0] + tapahtuma[1] == a and nimi(n) in tapahtuma[2]:
                            tapahtuma[1] += k
                            break
                    continue
                ryhmat.setdefault((a, k), []).append(n)
            for (a, k), ryhma in sorted(ryhmat.items()):
                if len(ryhma) > 3:
                    return None
                kadet[v].append([a, k, [nimi(n) for n in sorted(ryhma, key=lambda n: n.midi)]])
        alku_nelj += Fraction(tahtilaji[0] * 4, tahtilaji[1])
    if any("?" in s for v in kadet.values() for t in v for s in t[2]):
        return None
    if len(kadet[1]) < tahteja or len(kadet[2]) < tahteja // 2:
        return None   # liian tyhjä ollakseen kiinnostava
    return {
        "lahde": juuri.findtext("identification/source") or "",
        "tahtilaji": f"{tahtilaji[0]}/{tahtilaji[1]}",
        "kvintit": kvintit,
        "tahteja": tahteja,
        "oikea": [[float(a), float(k), s] for a, k, s in kadet[1]],
        "vasen": [[float(a), float(k), s] for a, k, s in kadet[2]],
    }


def main():
    tasot, kansio, ulos = sys.argv[1:4]
    tulos, nahdyt = [], set()
    for rivi in open(tasot, encoding="utf-8"):      # tiedosto on valmiiksi helpoimmasta vaikeimpaan
        r = json.loads(rivi)
        otsikko = r["csv"]["title"].strip().lower()
        # Säveltäjän nimi on usein vain otsikossa ("Czerny - Op. 599 No. 1"), joten katsotaan molemmat.
        saveltaja = (r["csv"]["composer_name"] + " " + otsikko).lower()
        saveltaja = "".join(c if c.isalpha() else " " for c in saveltaja).split()
        if not any(v in saveltaja for v in VAPAAT):
            continue
        if r["taso"] > 1 or r["tahtilaji"] not in TAHTILAJIT or otsikko in nahdyt:
            continue
        for tahteja in (8, 4):
            try:
                k = katkelma(Path(kansio) / "mxl" / r["mxl"], tahteja)
            except (ValueError, TypeError, KeyError, AttributeError):
                k = None
            if k:
                break
        if not k:
            continue
        nahdyt.add(otsikko)
        k.update(nimi=r["csv"]["title"], saveltaja=r["csv"]["composer_name"], lisenssi=r["csv"]["license"],
                 taso=r["taso"], pisteet=r["pisteet"])
        tulos.append(k)
        if len(tulos) >= ENINTAAN:
            break
    with open(ulos, "w", encoding="utf-8") as f:
        json.dump({"lahde": "PDMX (Long ym. 2024, CC BY 4.0); partituurit public domain / CC0, MuseScore",
                   "katkelmat": tulos}, f, ensure_ascii=False, separators=(",", ":"))
    print(len(tulos), "katkelmaa")


if __name__ == "__main__":
    main()
