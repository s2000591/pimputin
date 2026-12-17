"""Vastuualueiden rajatarkistus pull requesteille (ks. AGENTS.md).

Käyttö:  python .github/rajat.py HAARA tiedostolista.txt [merkintä ...]

Haaran nimen alku kertoo, kumpi tekoäly muutoksen teki: claude/... tai gpt/... . Tarkistus
epäonnistuu, jos muutos koskee toisen aluetta, tai jos se koskee sopimustiedostoja ilman
kehittäjän merkintää. Tämä tiedosto ajetaan aina päähaarasta (ei muutoshaarasta), joten
sääntöjä ei voi löysätä samassa pull requestissa. Työnkulkutiedostot tulevat muutoshaarasta,
joten kaikki .github/-kansion muutokset lasketaan sopimusmuutoksiksi.
"""
import sys

# Kenen haara ei saa koskea mihin. Avaimena haaran nimen alkuosa.
KIELLETYT = {
    "claude": ["harmonia/"],
    "gpt": ["pimputin/", "tests/", "tyokalut/", "tyopaja/"],
}
# Sopimukset ja itse tarkistus: muutos vaatii aina kehittäjän hyväksynnän, tekijästä riippumatta.
SOPIMUKSET = ["AGENTS.md", "CLAUDE.md", "docs/rajapinnat.md"]
SOPIMUSKANSIOT = [".github/"]
# Kehittäjä lisää tämän merkinnän (label) pull requestiin, kun hän hyväksyy sopimusmuutoksen.
# Tekoälyt eivät lisää sitä itse.
HYVAKSYNTA = "kehittaja-ok"


def tarkista(haara: str, tiedostot: list, merkinnat: list) -> list:
    """Palauttaa listan rikkomuksista (tyhjä lista = kaikki kunnossa)."""
    rikkomukset = []
    tekija = haara.split("/", 1)[0] if "/" in haara else ""
    for t in tiedostot:
        for kielletty in KIELLETYT.get(tekija, []):
            if t.startswith(kielletty):
                rikkomukset.append(f"{t}: haara '{haara}' ei saa muuttaa kansiota {kielletty} "
                                   f"(toisen vastuualue; kirjaa asia docs/viestit.md:hen)")
        sopimus = t in SOPIMUKSET or any(t.startswith(k) for k in SOPIMUSKANSIOT)
        if sopimus and HYVAKSYNTA not in merkinnat:
            rikkomukset.append(f"{t}: sopimustiedoston muutos vaatii kehittäjän hyväksynnän "
                               f"(merkintä '{HYVAKSYNTA}' pull requestiin)")
    return rikkomukset


def main():
    haara, polku, merkinnat = sys.argv[1], sys.argv[2], sys.argv[3:]
    with open(polku, encoding="utf-8") as f:
        tiedostot = [r.strip() for r in f if r.strip()]
    rikkomukset = tarkista(haara, tiedostot, merkinnat)
    print(f"Haara: {haara}   muuttuneita tiedostoja: {len(tiedostot)}")
    for r in rikkomukset:
        print("RAJARIKKOMUS:", r)
    if not rikkomukset:
        print("Rajat kunnossa.")
    sys.exit(1 if rikkomukset else 0)


if __name__ == "__main__":
    main()
