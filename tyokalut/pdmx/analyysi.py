"""PDMX-aineiston pianokappaleiden analyysi (ks. docs/pdmx.md).

Käyttö:
    python analyysi.py PDMX.csv PURETTU_KANSIO tulos.jsonl

PURETTU_KANSIO on kansio, johon mxl.tar.gz on purettu (sen alla on mxl/...).
Jokaisesta kelpaavasta kappaleesta kirjoitetaan yksi JSON-rivi: tunnusluvut ja laskurit
(rytmisolut, käsien yhteispeli, melodian ja basson liike, otteet). kooste.py laskee niistä taulukot.

Mukaan otetaan vain kappaleet, jotka
  - kuuluvat osajoukkoihin no_license_conflict ja deduplicated (ei lisenssiristiriitaa, ei kopioita),
  - ovat pianolle (MIDI-ohjelma 0) ja kahdella viivastolla (yksi osa + 2 viivastoa tai 2 osaa),
  - eivät sisällä laulun sanoja.

MusicXML luetaan itse (lxml), koska tarvitaan vain nuottien paikat tahdissa, kestot ja viivastot.
"""
import csv
import json
import sys
import zipfile
from collections import Counter
from fractions import Fraction
from multiprocessing import Pool
from pathlib import Path

from lxml import etree

# Tiedostot ovat verkosta: ei ulkoisia entiteettejä, ei verkkohakuja, ei jättipuita.
JASENNIN = dict(resolve_entities=False, no_network=True, huge_tree=False, recover=True)

ASKELINDEKSI = {"C": 0, "D": 1, "E": 2, "F": 3, "G": 4, "A": 5, "B": 6}
PUOLISAVEL = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
# Viivaston alin ja ylin viiva "viivastopaikkoina" (oktaavi * 7 + askel): G-avain E4..F5, F-avain G2..A3.
VIIVAT = {"G": (30, 38), "F": (18, 26)}
# Kvinttiympyrän etumerkit järjestyksessä: ylennykset F C G D A E B, alennukset B E A D G C F.
YLENNYKSET = "FCGDAEB"


def savellajin_muunnokset(kvintit: int) -> dict:
    """Sävellajin etumerkintä: askel -> muunnos (+1 ylennys, -1 alennus)."""
    if kvintit >= 0:
        return {a: 1 for a in YLENNYKSET[:kvintit]}
    return {a: -1 for a in YLENNYKSET[::-1][:-kvintit]}


def murto(osoittaja: int, nimittaja: int) -> str:
    """Paikka neljäsosina tekstinä: 0, 1/2, 3/4, 1 ..."""
    return str(Fraction(osoittaja, nimittaja))


def lue_xml(polku: Path):
    """Avaa .mxl-paketin (zip) ja palauttaa partituurin juurielementin."""
    with zipfile.ZipFile(polku) as z:
        nimet = [n for n in z.namelist() if n.endswith(".xml") and not n.startswith("META-INF")]
        if not nimet or z.getinfo(nimet[0]).file_size > 30_000_000:
            return None
        data = z.read(nimet[0])
    return etree.fromstring(data, etree.XMLParser(**JASENNIN))


class Nuotti:
    """Yksi soiva nuotti tahdissa. Paikat ja kestot ovat MusicXML:n jakoyksikköinä (divisions)."""
    __slots__ = ("alku", "kesto", "paikka", "midi", "isku", "tilap", "tupletti")

    def __init__(self, alku, kesto, paikka, midi, isku, tilap, tupletti):
        self.alku = alku          # alkuhetki tahdin alusta
        self.kesto = kesto
        self.paikka = paikka      # viivastopaikka (oktaavi * 7 + askel): asteaskeleet ilman sävellajin arvausta
        self.midi = midi
        self.isku = isku          # False, jos nuotti on sidottu edellisestä (ei uutta painallusta)
        self.tilap = tilap        # tilapäinen etumerkki (poikkeaa sävellajin etumerkinnästä)
        self.tupletti = tupletti


def lue_osa(osa, viivastosiirto: int, tila: dict) -> list:
    """Lukee yhden osan tahdit. Palauttaa listan: (tahtilaji, jako, epätäysi, {viivasto: [Nuotti]})."""
    tahdit = []
    jako, tahtilaji, kvintit = 1, (4, 4), 0
    muunnokset = {}
    for tahti in osa.iterfind("measure"):
        nuotit = {1: [], 2: []}
        kohta, pisin = 0, 0
        for e in tahti:
            nimi = e.tag
            if nimi == "attributes":
                d = e.findtext("divisions")
                if d:
                    jako = max(1, int(float(d)))
                t = e.find("time")
                if t is not None and t.findtext("beats") and t.findtext("beat-type"):
                    try:
                        tahtilaji = (int(t.findtext("beats")), int(t.findtext("beat-type")))
                    except ValueError:
                        tila["outo_tahtilaji"] = True
                k = e.find("key")
                if k is not None and k.findtext("fifths"):
                    kvintit = int(k.findtext("fifths"))
                    muunnokset = savellajin_muunnokset(kvintit)
                    tila["savellajit"].append((kvintit, k.findtext("mode") or ""))
                for c in e.iterfind("clef"):
                    v = int(c.get("number", "1")) + viivastosiirto
                    tila["avaimet"][v] = c.findtext("sign") or "G"
            elif nimi == "backup":
                kohta -= int(float(e.findtext("duration") or 0))
            elif nimi == "forward":
                kohta += int(float(e.findtext("duration") or 0))
                pisin = max(pisin, kohta)
            elif nimi == "note":
                if e.find("grace") is not None or e.find("cue") is not None:
                    continue   # korunuotit ja vihjenuotit eivät vie aikaa
                kesto = int(float(e.findtext("duration") or 0))
                sointu = e.find("chord") is not None
                alku = kohta - tila["edellinen_kesto"] if sointu else kohta
                p = e.find("pitch")
                if p is not None:
                    askel = p.findtext("step")
                    oktaavi = int(p.findtext("octave"))
                    muunnos = int(float(p.findtext("alter") or 0))
                    v = int(e.findtext("staff") or 1) + viivastosiirto
                    sidottu = any(s.get("type") == "stop" for s in e.iterfind("tie"))
                    nuotit.setdefault(v, []).append(Nuotti(
                        alku, kesto, oktaavi * 7 + ASKELINDEKSI[askel],
                        (oktaavi + 1) * 12 + PUOLISAVEL[askel] + muunnos,
                        not sidottu, muunnos != muunnokset.get(askel, 0),
                        e.find("time-modification") is not None))
                if not sointu:
                    kohta += kesto
                    tila["edellinen_kesto"] = kesto
                pisin = max(pisin, kohta)
        odotettu = Fraction(tahtilaji[0] * 4, tahtilaji[1]) * jako
        epataysi = tahti.get("implicit") == "yes" or pisin != odotettu
        tahdit.append((tahtilaji, jako, epataysi, nuotit, kvintit))
    return tahdit


def iskun_pituus(tahtilaji: tuple) -> Fraction:
    """Iskun pituus neljäsosina. Kolmijakoisissa (6/8, 9/8, 12/8) isku on pisteellinen neljäsosa."""
    n, d = tahtilaji
    if d == 8 and n in (6, 9, 12):
        return Fraction(3, 2)
    return Fraction(4, d)


def solu(nuotit: list, alku: int, loppu: int, jako: int) -> str:
    """Yhden iskun rytmisolu: iskujen paikat iskun alusta neljäsosina, esim. '0 1/2'.

    '~' = ei uutta iskua, mutta ääni soi edelliseltä iskulta; '-' = tauko koko iskun.
    """
    paikat = sorted({n.alku - alku for n in nuotit if n.isku and alku <= n.alku < loppu})
    if paikat:
        return " ".join(murto(p, jako) for p in paikat)
    soi = any(n.alku < loppu and n.alku + n.kesto > alku for n in nuotit)
    return "~" if soi else "-"


def analysoi(polku: str) -> dict | None:
    """Yhden kappaleen tunnusluvut ja laskurit. None, jos kappale ei kelpaa."""
    try:
        juuri = lue_xml(Path(polku))
    except (OSError, zipfile.BadZipFile, etree.XMLSyntaxError, KeyError):
        return None
    if juuri is None or juuri.tag != "score-partwise":
        return None
    osat = juuri.findall("part")
    tila = {"savellajit": [], "avaimet": {1: "G", 2: "F"}, "edellinen_kesto": 0}
    try:
        if len(osat) == 1:
            tahdit = lue_osa(osat[0], 0, tila)
        elif len(osat) == 2:
            # Kaksi yhden viivaston osaa: ensimmäinen on oikea käsi, toinen vasen.
            a, b = lue_osa(osat[0], 0, tila), lue_osa(osat[1], 1, tila)
            if len(a) != len(b):
                return None
            tahdit = []
            for x, y in zip(a, b):
                if x[0] != y[0] or x[1] != y[1]:
                    return None
                tahdit.append((x[0], x[1], x[2] or y[2], {1: x[3][1], 2: y[3].get(2, [])}, x[4]))
        else:
            return None
    except (ValueError, TypeError, KeyError):
        return None
    # Kelpaa vain, jos molemmilla viivastoilla on nuotteja (muuten kyse on yhden viivaston melodiasta).
    maara = {v: sum(len(t[3].get(v, [])) for t in tahdit) for v in (1, 2)}
    if maara[1] < 8 or maara[2] < 8 or len(tahdit) < 4 or tila.get("outo_tahtilaji"):
        return None
    if any(v > 2 and n for t in tahdit for v, n in t[3].items()):
        return None   # kolme viivastoa tai enemmän

    solut, tahtikuviot, parit = Counter(), Counter(), Counter()
    otteet, liike, yhdessa, apuviivat = Counter(), Counter(), Counter(), Counter()
    siirtymat = {1: Counter(), 2: Counter()}     # (edellinen askel, askel) ylimmälle / alimmalle äänelle
    askeleet = {1: Counter(), 2: Counter()}
    tahtilajit = Counter()
    edellinen = {1: None, 2: None}               # edellinen viivastopaikka linjassa
    edellinen_askel = {1: None, 2: None}
    edellinen_yhteinen = None                    # edellinen kohta, jossa molemmat kädet iskivät
    summa = Counter()
    korkeudet = {1: [], 2: []}

    for tahtilaji, jako, epataysi, nuotit, _ in tahdit:
        avain = f"{tahtilaji[0]}/{tahtilaji[1]}"
        tahtilajit[avain] += 1
        isku = iskun_pituus(tahtilaji) * jako
        pituus = Fraction(tahtilaji[0] * 4, tahtilaji[1]) * jako
        iskut = {}
        for v in (1, 2):
            kasi = nuotit.get(v, [])
            ryhmat = {}
            for n in kasi:
                summa["nuotteja"] += 1
                summa["tilap"] += n.tilap
                summa["tupletti"] += n.tupletti
                korkeudet[v].append(n.midi)
                alin, ylin = VIIVAT.get(tila["avaimet"].get(v, "G"), VIIVAT["G"])
                apuviivat[f"{v}:{'ala' if n.paikka < alin - 1 else 'yla' if n.paikka > ylin + 1 else 'sisa'}"] += 1
                if n.isku:
                    ryhmat.setdefault(n.alku, []).append(n)
            iskut[v] = ryhmat
            summa[f"iskuja{v}"] += len(ryhmat)
            for alku in sorted(ryhmat):
                ryhma = sorted(ryhmat[alku], key=lambda n: n.paikka)
                # Ote: äänten välit alimmasta ylöspäin asteina (3 = terssi, 8 = oktaavi).
                valit = sorted({n.paikka - ryhma[0].paikka + 1 for n in ryhma[1:]} - {1})
                otteet[f"{v}:{'-'.join(map(str, valit)) or '1'}"] += 1
                # Linja: oikean käden ylin ääni on melodia, vasemman alin on basso.
                paikka = ryhma[-1].paikka if v == 1 else ryhma[0].paikka
                if edellinen[v] is not None:
                    askel = max(-8, min(8, paikka - edellinen[v]))
                    askeleet[v][askel] += 1
                    if edellinen_askel[v] is not None:
                        siirtymat[v][f"{edellinen_askel[v]},{askel}"] += 1
                    edellinen_askel[v] = askel
                edellinen[v] = paikka
        # Käsien yhteispeli: iskeekö kohdassa oikea, vasen vai molemmat.
        for alku in sorted(set(iskut[1]) | set(iskut[2])):
            o, va = alku in iskut[1], alku in iskut[2]
            yhdessa["molemmat" if o and va else "oikea" if o else "vasen"] += 1
            if o and va:
                nyt = (max(n.paikka for n in iskut[1][alku]), min(n.paikka for n in iskut[2][alku]))
                if edellinen_yhteinen is not None:
                    do, dv = nyt[0] - edellinen_yhteinen[0], nyt[1] - edellinen_yhteinen[1]
                    if do == 0 and dv == 0:
                        liike["paikallaan"] += 1
                    elif do == 0 or dv == 0:
                        liike["toinen_paikallaan"] += 1
                    elif (do > 0) == (dv > 0):
                        liike["sama_suunta"] += 1
                    else:
                        liike["vastaliike"] += 1
                edellinen_yhteinen = nyt
        if epataysi or isku.denominator != 1:
            summa["epataysia"] += 1
            continue
        isku, pituus = int(isku), int(pituus)
        kuviot = {}
        for v in (1, 2):
            kasi = nuotit.get(v, [])
            rivi = [solu(kasi, a, a + isku, jako) for a in range(0, pituus, isku)]
            kuviot[v] = rivi
            for s in rivi:
                solut[f"{avain}|{v}|{s}"] += 1
            tahtikuviot[f"{avain}|{v}|{' , '.join(rivi)}"] += 1
        for s1, s2 in zip(kuviot[1], kuviot[2]):
            parit[f"{avain}|{s1}|{s2}"] += 1
        summa["tahteja"] += 1
        summa["neljasosia"] += Fraction(pituus, jako)

    if summa["tahteja"] < 4:
        return None
    paa = tahtilajit.most_common(1)[0][0]
    kvintit = Counter(t[4] for t in tahdit).most_common(1)[0][0]
    moodi = next((m for k, m in tila["savellajit"] if k == kvintit and m), "")
    nelj = float(summa["neljasosia"])
    iskuja = summa["iskuja1"] + summa["iskuja2"]
    nopeat = sum(c for k, c in solut.items() if any("/" in p and Fraction(p).denominator >= 4
                                                    for p in k.split("|")[2].split() if p not in "~-"))
    hypyt = sum(c for v in (1, 2) for a, c in askeleet[v].items() if abs(a) >= 3)
    liikkeet = sum(askeleet[1].values()) + sum(askeleet[2].values())
    return {
        "mxl": polku.split("/mxl/", 1)[-1],
        "tahtilaji": paa,
        "tahtilajeja": len(tahtilajit),
        "kvintit": kvintit,
        "moodi": moodi,
        "savellajeja": len({k for k, _ in tila["savellajit"]}),
        "tahteja": summa["tahteja"],
        "nuotteja": summa["nuotteja"],
        # Vaikeuden piirteet (kooste.py tekee näistä tasot)
        "tiheys": iskuja / nelj,                                   # iskuja per neljäsosa, kädet yhteensä
        "moniaanisyys": summa["nuotteja"] / max(1, iskuja),        # nuotteja per isku
        "tilap": summa["tilap"] / summa["nuotteja"],               # tilapäisten etumerkkien osuus
        "tupletit": summa["tupletti"] / summa["nuotteja"],
        "nopeat": nopeat / max(1, sum(solut.values())),            # iskut, joissa on 16-osia tai nopeampaa
        "hypyt": hypyt / max(1, liikkeet),                         # kvartti tai suurempi liike linjassa
        "ala1": max(korkeudet[1]) - min(korkeudet[1]),
        "ala2": max(korkeudet[2]) - min(korkeudet[2]),
        "yhdessa": dict(yhdessa),
        "liike": dict(liike),
        "apuviivat": dict(apuviivat),
        "solut": dict(solut),
        "tahtikuviot": dict(tahtikuviot.most_common(40)),
        "parit": dict(parit),
        "otteet": dict(otteet),
        "askeleet": {str(v): {str(a): c for a, c in askeleet[v].items()} for v in (1, 2)},
        "siirtymat": {str(v): dict(siirtymat[v]) for v in (1, 2)},
    }


def valitse(csv_polku: str, kansio: str) -> list:
    """Poimii PDMX.csv:stä kelpaavat pianokappaleet. Palauttaa (mxl-polku, csv-tiedot) -parit."""
    csv.field_size_limit(10 ** 9)
    valitut = []
    with open(csv_polku, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["subset:no_license_conflict"] != "True" or r["subset:deduplicated"] != "True":
                continue
            if r["tracks"] not in ("0", "0-0") or r["mxl"] == "NA" or r["has_lyrics"] == "True":
                continue
            tiedot = {k: r[k] for k in ("complexity", "rating", "n_ratings", "title", "composer_name",
                                        "license", "genres")}
            valitut.append((str(Path(kansio) / r["mxl"][2:]), tiedot))
    return valitut


def main():
    csv_polku, kansio, tulos = sys.argv[1:4]
    valitut = valitse(csv_polku, kansio)
    tiedot = dict(valitut)
    print(f"valittu {len(valitut)} kappaletta", flush=True)
    kelpaa = 0
    with Pool(2) as allas, open(tulos, "w", encoding="utf-8") as ulos:
        for i, t in enumerate(allas.imap_unordered(analysoi, [p for p, _ in valitut], chunksize=50)):
            if t is not None:
                avain = next(p for p in (str(Path(kansio) / "mxl" / t["mxl"]),))
                t["csv"] = tiedot[avain]
                ulos.write(json.dumps(t, ensure_ascii=False) + "\n")
                kelpaa += 1
            if i % 2000 == 0:
                print(i, kelpaa, flush=True)
    print(f"kelpasi {kelpaa} / {len(valitut)}")


if __name__ == "__main__":
    main()
