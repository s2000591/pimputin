"""Vastuualueiden rajatarkistuksen testit (.github/rajat.py)."""
import importlib.util
from pathlib import Path

polku = Path(__file__).resolve().parent.parent / ".github" / "rajat.py"
spec = importlib.util.spec_from_file_location("rajat", polku)
rajat = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rajat)


def test_oma_alue_kelpaa():
    assert rajat.tarkista("claude/rytmi", ["pimputin/taito.py", "tests/test_logiikka.py", "docs/tiekartta.md"], []) == []
    assert rajat.tarkista("gpt/savel", ["harmonia/src/savel.cpp", "docs/viestit.md"], []) == []


def test_toisen_alue_ei_kelpaa():
    assert len(rajat.tarkista("claude/korjaus", ["harmonia/src/savel.cpp"], [])) == 1
    r = rajat.tarkista("gpt/apu", ["pimputin/teoria.py", "tests/test_logiikka.py", "tyokalut/pdmx/kooste.py"], [])
    assert len(r) == 3 and "toisen vastuualue" in r[0]
    assert len(rajat.tarkista("gpt/apu", ["tyopaja/src/kappale.cpp"], [])) == 1
    assert rajat.tarkista("claude/paja", ["tyopaja/src/kappale.cpp"], []) == []


def test_sopimukset_vaativat_kehittajan_merkinnan():
    for haara in ("claude/x", "gpt/x", "kehittajan-oma"):
        assert len(rajat.tarkista(haara, ["AGENTS.md", ".github/rajat.py"], [])) == 2
        assert rajat.tarkista(haara, ["AGENTS.md", ".github/rajat.py"], ["kehittaja-ok"]) == []
    # Kaikki .github/-kansion muutokset ovat sopimusmuutoksia (myös uusi työnkulku).
    assert len(rajat.tarkista("gpt/ci", [".github/workflows/harmonia.yml", "harmonia/CMakeLists.txt"], [])) == 1
    # Merkintä ei silti päästä toisen alueelle.
    assert len(rajat.tarkista("gpt/x", ["pimputin/taito.py"], ["kehittaja-ok"])) == 1
