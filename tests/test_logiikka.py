"""Logiikan testit: teoria, taitomalli, generaattori, arvio ja tallennus (ilman pygamea)."""
import random

from pimputin import teoria, generaattori, arvio, tallennus
from pimputin.taito import Taito, ALUEET


# --- teoria ---------------------------------------------------------------------------------------

def test_nimet_ja_paikat():
    assert teoria.nimi(60) == "C4"
    # Diskantin alin viiva on E4, ylin F5.
    assert teoria.paikka(64).askel("treble") == 0
    assert teoria.paikka(77).askel("treble") == 8
    # Keski-C on ensimmäisellä apuviivalla diskantin alla ja basson yllä.
    assert teoria.paikka(60).askel("treble") == -2
    assert teoria.paikka(60).askel("bass") == 10
    # Basson alin viiva G2.
    assert teoria.paikka(43).askel("bass") == 0


def test_etumerkit():
    # G-duurissa F# ei tarvitse näkyvää merkkiä, F tarvitsee palautusmerkin.
    assert teoria.paikka(66, "G").etumerkki is None
    assert teoria.paikka(65, "G").etumerkki == "n"
    # C-duurissa F# kirjoitetaan ylennyksellä, F-duurissa Bb ilman merkkiä.
    assert teoria.paikka(66, "C").etumerkki == "#"
    assert teoria.paikka(70, "F").etumerkki is None
    assert teoria.paikka(70, "F").diatoninen == teoria.paikka(71, "C").diatoninen   # B-kirjain
    # Eb-duurissa Eb samalla paikalla kuin E.
    assert teoria.paikka(63, "Eb").diatoninen == teoria.paikka(64, "C").diatoninen


def test_asteikot_ja_soinnut():
    assert teoria.asteikko("D") == [2, 4, 6, 7, 9, 11, 1]
    assert teoria.kolmisointu(57, "C") == (57, 60, 64)           # Am
    assert teoria.soinnun_nimi((57, 60, 64), "C") == "Am"
    assert teoria.soinnun_nimi((67, 71, 74), "C") == "G"
    assert teoria.soinnun_nimi((70, 74, 77), "F") == "Bb"
    assert teoria.asteaskel(60, 2, "C") == 64
    assert teoria.asteaskel(60, -1, "C") == 59


def test_mollit():
    assert teoria.asteikko("Am") == [9, 11, 0, 2, 4, 5, 7]
    assert teoria.asteikko("Gm") == [7, 9, 10, 0, 2, 3, 5]
    assert teoria.perussointu_pc("Dm") == {2, 5, 9}
    assert teoria.savellajin_nimi("Em") == "E minor" and teoria.savellajin_nimi("Bb") == "Bb major"


def test_otteet_ja_nimet():
    assert teoria.ote(60, "R", "C") == (60, 64, 67)
    assert teoria.ote(64, "1", "C") == (64, 67, 72)          # C-duuri, 1. käännös
    assert teoria.ote(67, "2", "C") == (67, 72, 76)          # C-duuri, 2. käännös
    assert teoria.otteen_nimi((64, 67, 72), "C") == "C chord (1st inversion)"
    assert teoria.otteen_nimi((67, 72, 76), "C") == "C chord (2nd inversion)"
    assert teoria.otteen_nimi((57, 60, 64), "C") == "Am chord"
    assert teoria.otteen_nimi((60, 64), "C") == "third C4-E4"
    assert teoria.otteen_nimi((60, 72), "C") == "octave C4-C5"
    assert teoria.otteen_nimi((70,), "F") == "Bb4"


def test_virhetyypit():
    v = teoria.virhetyyppi
    assert v(66, 65, "treble", "G") == "accidental"           # F# -> F: etumerkki unohtui
    assert v(64, 76, "treble") == "octave"
    assert v(64, 65, "treble") == "step"
    assert v(64, 67, "treble") == "third"                     # viereinen viiva
    assert v(64, 72, "treble") == "far"
    # Diskantin alin viiva E4 luettuna bassoavaimen mukaan = G2
    assert v(64, 43, "treble", "C", True) == "clef"
    assert v(43, 64, "bass", "C", True) == "clef"
    assert v(64, 43, "treble", "C", False) == "far"


def test_kuviot():
    assert teoria.kuvio((1, 1, 1)) == "scale up"
    assert teoria.kuvio((-1, 1, -1)) == "neighbour"
    assert teoria.kuvio((2, 2, 2)) == "thirds"
    assert teoria.kuvio((4, -1, -1)) == "leap"
    assert teoria.kuvio((1, 1, -1)) == "turn"
    assert teoria.kuvio((0, 0, 0)) == "repeat"


def test_basso_hyppii_enemman_kuin_melodia():
    """Opitut taulut: bassolinjassa on enemmän kvartteja, kvinttejä ja oktaaveja."""
    def isot(avain):
        t = Taito(); t.tasot.update(rytmi=1)
        t.tasot[avain] = 2
        rng = random.Random(2); n = iso = 0
        for _ in range(300):
            m = generaattori.melodiatehtava(t, generaattori.Asetukset((avain,)), rng)
            n += len(m.askeleet); iso += sum(1 for a in m.askeleet if abs(a) >= 3)
        return iso / n
    assert generaattori.OPITTU is not None
    assert isot("bass") > isot("treble") * 1.15


# --- taitomalli -----------------------------------------------------------------------------------

def test_heikko_painaa_enemman():
    t = Taito()
    for _ in range(5):
        t.kirjaa("a", True, 800)
        t.kirjaa("b", False, 800)
    assert t.paino("b") > t.paino("a")
    # Uusi, näkemätön asia saa reilun painon.
    assert t.paino("uusi") > t.paino("a")


def test_hidas_ei_ole_opittu():
    t = Taito()
    for _ in range(5):
        t.kirjaa("nopea", True, 700)
        t.kirjaa("hidas", True, 4000)
    assert t.paino("hidas") > t.paino("nopea")
    assert t.asia("nopea").hallussa() and not t.asia("hidas").hallussa()


def test_painotettu_arvonta_suosii_heikkoa():
    t = Taito()
    for _ in range(6):
        t.kirjaa("helppo", True, 600)
        t.kirjaa("vaikea", False)
    rng = random.Random(1)
    otos = [t.arvo(["helppo", "vaikea"], rng) for _ in range(400)]
    assert otos.count("vaikea") > otos.count("helppo") * 2


def test_alue_avautuu_kun_hallussa():
    t = Taito()
    alin, ylin = t.alue("treble")
    for _ in range(4):
        for n in teoria.savellajin_savelet("C", alin, ylin):
            t.kirjaa(f"nuotti:treble:{n}", True, 700)
    ilm = t.tarkista_tasot(["treble"])
    assert t.tasot["treble"] == 1 and ilm
    assert t.alue("treble") == ALUEET["treble"][1][1:]


def test_musiikkitaso_kasvaa():
    t = Taito()
    assert t.musiikkitaso("treble") == 0
    t.tasot.update(treble=2, rytmi=3, savellaji=8)
    assert t.musiikkitaso("treble") == 4


def test_tallennus_edestakaisin(tmp_path):
    t = Taito()
    t.kirjaa("nuotti:treble:60", False, 2000)
    t.tasot["bass"] = 1
    p = tmp_path / "edistyminen.json"
    tallennus.tallenna(p, {"taito": t.sanakirjaksi()})
    t2 = Taito.sanakirjasta(tallennus.lataa(p)["taito"])
    assert t2.asia("nuotti:treble:60").n == 1 and t2.tasot["bass"] == 1


def test_rikkinainen_tiedosto_siirretaan_talteen(tmp_path):
    p = tmp_path / "edistyminen.json"
    p.write_text("{ei jsonia", encoding="utf-8")
    assert tallennus.lataa(p) == {}
    assert (tmp_path / "edistyminen-broken.json").exists()


# --- generaattori ---------------------------------------------------------------------------------

def test_nuottitehtava_pysyy_alueella():
    t = Taito()
    rng = random.Random(3)
    a = generaattori.Asetukset(nuottiavaimet=("treble", "bass"), soinnut=True)
    for _ in range(200):
        tt = generaattori.nuottitehtava(t, a, rng)
        alin, ylin = t.alue(tt.avain)
        for s in tt.tapahtumat[0].savelet:
            assert alin <= s <= ylin
        assert len(tt.tapahtumat[0].savelet) in (1, 2, 3)


def test_melodia_tahdit_taynna_ja_loppuu_perussaveleen():
    t = Taito()
    rng = random.Random(5)
    for rytmi in range(4):
        t.tasot["rytmi"] = rytmi
        t.tasot["savellaji"] = 4
        for _ in range(60):
            m = generaattori.melodiatehtava(t, generaattori.Asetukset(), rng)
            assert abs(sum(e.kesto for e in m.tapahtumat) - m.iskuja) < 1e-9
            assert m.tapahtumat[-1].savelet[0] % 12 == teoria.perussavel_pc(m.savellaji)
            alin, ylin = t.alue(m.avain)
            assert all(alin <= e.savelet[0] <= ylin for e in m.tapahtumat)
            # Viimeiseen nuottiin tullaan enintään terssin askeleella.
            assert abs(m.askeleet[-1]) <= 2
            assert len(m.askeleet) == len(m.tapahtumat) - 1


# --- arvio ----------------------------------------------------------------------------------------

def _tehtava(savelet_lista):
    tap = [generaattori.Tapahtuma(i, 1, s, f"x:{i}") for i, s in enumerate(savelet_lista)]
    return generaattori.Tehtava("melody", "treble", "C", tap, 1)


def test_odottava_arvio_vaara_ja_oikea():
    a = arvio.OdottavaArvio(_tehtava([(60,), (62,)]), 0)
    r = a.nuotti_alas(61, 500)
    assert r and not r.oikein and a.kohta == 0
    r = a.nuotti_alas(60, 900)
    assert r.ratkesi and not r.oikein and a.kohta == 1   # meni väärin ensin -> ei onnistunut
    r = a.nuotti_alas(62, 1300)
    assert r.ratkesi and r.oikein and r.aika_ms == 400 and a.valmis


def test_sointu_ikkunassa():
    a = arvio.OdottavaArvio(_tehtava([(60, 64, 67)]), 0)
    assert a.nuotti_alas(60, 1000) is None
    assert a.nuotti_alas(64, 1050) is None
    r = a.nuotti_alas(67, 1100)
    assert r.oikein and a.valmis


def test_sointu_liian_hajallaan_ei_kelpaa():
    a = arvio.OdottavaArvio(_tehtava([(60, 64, 67)]), 0)
    a.nuotti_alas(60, 1000)
    a.nuotti_alas(64, 1400)
    assert a.nuotti_alas(67, 1800) is None and not a.valmis


def test_rytmiarvio():
    teht = _tehtava([(60,), (62,), (64,)])
    a = arvio.RytmiArvio(teht, 60, 1000)        # isku = 1000 ms
    assert a.nuotti_alas(60, 1030).ajoitus == "ok"
    r = a.nuotti_alas(62, 1850)                  # 150 ms etuajassa
    assert r.ajoitus == "early" and r.oikein
    uudet = a.paata(3500)                        # kolmas jäi soittamatta
    assert len(uudet) == 1 and uudet[0].ajoitus == "miss" and a.valmis
