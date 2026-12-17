"""Kokoaa analyysi.py:n kappalekohtaisista riveistä taulukot ohjelmalle ja raportin dokumenttiin.

Käyttö:
    python kooste.py tulos.jsonl ../../pimputin/data/pdmx.json tasot.jsonl > raportti.txt

tasot.jsonl saa jokaisen kappaleen tason ja vaikeuspisteet (katkelmat.py käyttää sitä).

Vaikeustasot (0 = helpoin viidennes ... 4 = vaikein) lasketaan itse kappaleen piirteistä samalla
ajatuksella kuin GiantMIDI-analyysissa: jokaisen piirteen sijaluku (0..1) ja niiden keskiarvo.
"""
import json
import sys
from bisect import bisect_left
from collections import Counter, defaultdict

PIIRTEET = ["tiheys", "moniaanisyys", "tilap", "tupletit", "nopeat", "hypyt", "ala", "etumerkit"]
ASKELEET = list(range(-8, 9))
KADET = {"1": "oikea", "2": "vasen"}


def jakoluokka(tahtilaji: str) -> str:
    """Rytmisolut yhdistetään iskun mukaan: 'nelj' = isku on neljäsosa, 'kolmi' = pisteellinen neljäsosa."""
    n, d = tahtilaji.split("/")
    if d == "4":
        return "nelj"
    if d == "8" and n in ("6", "9", "12"):
        return "kolmi"
    if d == "2":
        return "puoli"
    return "muu"


def osuudet(laskuri: Counter, maara: int) -> list:
    """Yleisimmät avaimet osuuksineen: [[avain, osuus], ...]."""
    summa = sum(laskuri.values()) or 1
    return [[k, round(c / summa, 4)] for k, c in laskuri.most_common(maara)]


def siirtymataulu(askeleet: Counter, siirtymat: Counter) -> dict:
    """Sama muoto kuin giantmidi.json: alkujakauma ja 17 x 17 siirtymätaulu askelille -8..8."""
    summa = sum(askeleet.values()) or 1
    alku = [round(askeleet.get(str(a), 0) / summa, 4) for a in ASKELEET]
    taulu = []
    for e in ASKELEET:
        rivi = [siirtymat.get(f"{e},{a}", 0) for a in ASKELEET]
        s = sum(rivi)
        taulu.append([round(x / s, 4) for x in rivi] if s >= 50 else alku)   # harvinaisille riveille alkujakauma
    return {"alku": alku, "siirtyma": taulu}


def parin_tyyppi(oikea: str, vasen: str) -> str:
    """Luokittelee yhden iskun: mitä kädet tekevät suhteessa toisiinsa."""
    o, v = oikea not in "~-", vasen not in "~-"
    if o and v:
        return "sama rytmi" if oikea == vasen else "eri rytmit yhtä aikaa"
    if o:
        return "oikea soittaa, vasen pitää" if vasen == "~" else "oikea soittaa, vasen tauolla"
    if v:
        return "vasen soittaa, oikea pitää" if oikea == "~" else "vasen soittaa, oikea tauolla"
    return "kumpikaan ei iske"


def main():
    rivit = [json.loads(r) for r in open(sys.argv[1], encoding="utf-8")]
    for r in rivit:
        r["ala"] = r["ala1"] + r["ala2"]
        r["etumerkit"] = abs(r["kvintit"])
    # Vaikeuspisteet: piirteiden sijalukujen keskiarvo.
    for p in PIIRTEET:
        arvot = sorted(r[p] for r in rivit)
        for r in rivit:
            r.setdefault("sijat", []).append(bisect_left(arvot, r[p]) / len(arvot))
    for r in rivit:
        r["pisteet"] = sum(r["sijat"]) / len(PIIRTEET)
    jarj = sorted(r["pisteet"] for r in rivit)
    rajat = [jarj[len(jarj) * i // 5] for i in range(1, 5)]
    for r in rivit:
        r["taso"] = sum(r["pisteet"] >= x for x in rajat)

    with open(sys.argv[3], "w", encoding="utf-8") as f:
        for r in sorted(rivit, key=lambda r: r["pisteet"]):
            f.write(json.dumps({"mxl": r["mxl"], "taso": r["taso"], "pisteet": round(r["pisteet"], 4),
                                "tahtilaji": r["tahtilaji"], "tahtilajeja": r["tahtilajeja"],
                                "savellajeja": r["savellajeja"], "csv": r["csv"]}, ensure_ascii=False) + "\n")

    print(f"kappaleita {len(rivit)}, tahteja {sum(r['tahteja'] for r in rivit)}, "
          f"nuotteja {sum(r['nuotteja'] for r in rivit)}")
    print("lisenssit", Counter(r["csv"]["license"] for r in rivit).most_common())
    print("tyylilajit", Counter(r["csv"]["genres"] for r in rivit).most_common(8))
    print("tahtilajit (kappaleita)", osuudet(Counter(r["tahtilaji"] for r in rivit), 12))
    print("sävellajit (kvintit)", osuudet(Counter(r["kvintit"] for r in rivit), 15))
    print("moodi", Counter(r["moodi"] for r in rivit).most_common(5))
    print("tahtilaji vaihtuu kesken", sum(r["tahtilajeja"] > 1 for r in rivit) / len(rivit))
    print("sävellaji vaihtuu kesken", sum(r["savellajeja"] > 1 for r in rivit) / len(rivit))

    # PDMX:n oma complexity-sarake vastaan oma taso (ristiintaulukko).
    risti = Counter((r["csv"]["complexity"], r["taso"]) for r in rivit)
    print("\ncomplexity x taso")
    for c in sorted({k[0] for k in risti}):
        print(" ", c, [risti[(c, t)] for t in range(5)])

    tasot = []
    kaikki = {"taso": "kaikki"}
    for taso in list(range(5)) + ["kaikki"]:
        joukko = rivit if taso == "kaikki" else [r for r in rivit if r["taso"] == taso]
        solut = defaultdict(Counter)        # (jakoluokka, käsi) -> solu
        tahtikuviot = defaultdict(Counter)  # (tahtilaji, käsi) -> kuvio
        parit = defaultdict(Counter)        # jakoluokka -> "oikea|vasen"
        tyypit = Counter()
        yhdessa, liike, apu = Counter(), Counter(), Counter()
        otteet = defaultdict(Counter)
        ask = {"1": Counter(), "2": Counter()}
        siir = {"1": Counter(), "2": Counter()}
        for r in joukko:
            for k, c in r["solut"].items():
                tl, kasi, s = k.split("|")
                solut[(jakoluokka(tl), kasi)][s] += c
            for k, c in r["tahtikuviot"].items():
                tl, kasi, s = k.split("|")
                tahtikuviot[(tl, kasi)][s] += c
            for k, c in r["parit"].items():
                tl, o, v = k.split("|")
                parit[jakoluokka(tl)][f"{o} | {v}"] += c
                tyypit[parin_tyyppi(o, v)] += c
            yhdessa.update(r["yhdessa"])
            liike.update(r["liike"])
            apu.update(r["apuviivat"])
            for k, c in r["otteet"].items():
                kasi, o = k.split(":")
                otteet[kasi][o] += c
            for v in ("1", "2"):
                ask[v].update(r["askeleet"][v])
                siir[v].update(r["siirtymat"][v])

        def ka(p):
            return round(sum(r[p] for r in joukko) / len(joukko), 3)

        tulos = {
            "kappaleita": len(joukko),
            "piirteet": {p: ka(p) for p in PIIRTEET},
            "tahtilajit": osuudet(Counter(r["tahtilaji"] for r in joukko), 8),
            "savellajit": osuudet(Counter(f"{r['kvintit']}{'m' if r['moodi'] == 'minor' else ''}" for r in joukko), 10),
            "rytmisolut": {jl: {KADET[k]: osuudet(solut[(jl, k)], 30) for k in KADET} for jl in ("nelj", "kolmi", "puoli")},
            "tahtikuviot": {tl: {KADET[k]: osuudet(tahtikuviot[(tl, k)], 30) for k in KADET}
                            for tl in ("4/4", "3/4", "2/4", "6/8")},
            "kasiparit": {jl: osuudet(parit[jl], 40) for jl in ("nelj", "kolmi")},
            "yhteispeli": dict(osuudet(tyypit, 10)),
            "iskut": dict(osuudet(yhdessa, 3)),
            "liike": dict(osuudet(liike, 4)),
            "otteet": {KADET[k]: osuudet(otteet[k], 15) for k in KADET},
            "apuviivat": {KADET[k]: {p: round(apu[f"{k}:{p}"] / max(1, sum(apu[f"{k}:{q}"] for q in ("ala", "sisa", "yla"))), 4)
                                     for p in ("ala", "sisa", "yla")} for k in KADET},
            "mel": siirtymataulu(ask["1"], siir["1"]),
            "bas": siirtymataulu(ask["2"], siir["2"]),
        }
        # Raportti
        print(f"\n===== TASO {taso}: {len(joukko)} kappaletta =====")
        print("piirteet", tulos["piirteet"])
        print("tahtilajit", tulos["tahtilajit"])
        print("sävellajit", tulos["savellajit"])
        print("iskut", tulos["iskut"], "| liike", tulos["liike"])
        print("yhteispeli", tulos["yhteispeli"])
        print("apuviivat", tulos["apuviivat"])
        for jl in ("nelj", "kolmi", "puoli"):
            for k in KADET.values():
                lista = tulos["rytmisolut"][jl][k]
                kattavuus = [round(sum(o for _, o in lista[:n]), 3) for n in (5, 10, 20, 30)]
                print(f"solut {jl} {k}: kattavuus 5/10/20/30 = {kattavuus}")
                print("   ", lista[:14])
        for tl in ("4/4", "3/4", "6/8"):
            for k in KADET.values():
                lista = tulos["tahtikuviot"][tl][k]
                print(f"tahtikuviot {tl} {k}: 30 yleisintä kattaa {round(sum(o for _, o in lista), 3)}")
                print("   ", lista[:8])
        print("käsiparit nelj", tulos["kasiparit"]["nelj"][:14])
        print("käsiparit kolmi", tulos["kasiparit"]["kolmi"][:8])
        print("otteet", {k: v[:10] for k, v in tulos["otteet"].items()})
        for nimi, v in (("mel", "1"), ("bas", "2")):
            s = sum(ask[v].values())
            luokat = Counter()
            for a, c in ask[v].items():
                luokat[min(abs(int(a)), 8)] += c
            print(nimi, "askeleet |a|:", {a: round(c / s, 3) for a, c in sorted(luokat.items())},
                  "ylös", round(sum(c for a, c in ask[v].items() if int(a) > 0) / s, 3))
        if taso == "kaikki":
            kaikki = tulos
        else:
            tasot.append(tulos)

    ulos = {
        "lahde": "PDMX (Long ym. 2024, CC BY 4.0), osajoukot no_license_conflict + deduplicated, "
                 f"{len(rivit)} pianokappaletta kahdella viivastolla",
        "askeleet": ASKELEET,
        "selite": {"solu": "iskujen paikat iskun alusta neljäsosina; ~ = ääni soi edelliseltä, - = tauko",
                   "nelj": "isku on neljäsosa (2/4, 3/4, 4/4)", "kolmi": "isku on pisteellinen neljäsosa (6/8, 9/8, 12/8)",
                   "puoli": "isku on puolinuotti (2/2, 3/2)", "kasiparit": "oikean käden solu | vasemman käden solu"},
        "tasot": tasot,
        "kaikki": kaikki,
    }
    with open(sys.argv[2], "w", encoding="utf-8") as f:
        json.dump(ulos, f, ensure_ascii=False, separators=(",", ":"))


if __name__ == "__main__":
    main()
