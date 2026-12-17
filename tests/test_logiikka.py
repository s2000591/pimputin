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
    t.tasot.update(treble=2, rytmi=6, savellaji=8)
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


def _taynna(m):
    """Nuotit ja tauot täyttävät jokaisen viivaston tahdit tarkalleen, ilman päällekkäisyyksiä."""
    for av in {o[0] for e in m.tapahtumat for o in m.osat(e)}:
        palat = sorted([(e.alku, o[2]) for e in m.tapahtumat for o in m.osat(e) if o[0] == av]
                       + [(a, k) for tav, a, k in m.tauot if tav == av])
        kohta = 0.0
        for alku, kesto in palat:
            assert abs(alku - kohta) < 1e-9, (av, palat)
            kohta += kesto
        assert abs(kohta - m.iskuja) < 1e-9, (av, palat)


def test_melodia_tahdit_taynna_ja_loppuu_perussaveleen():
    t = Taito()
    rng = random.Random(5)
    for rytmi in range(8):
        t.tasot["rytmi"] = rytmi
        t.tasot["savellaji"] = 4
        for _ in range(80):
            m = generaattori.melodiatehtava(t, generaattori.Asetukset(), rng)
            _taynna(m)
            assert m.tapahtumat[-1].savelet[0] % 12 == teoria.perussavel_pc(m.savellaji)
            alin, ylin = t.alue(m.avain)
            assert all(alin <= e.savelet[0] <= ylin for e in m.tapahtumat)
            # Viimeiseen nuottiin tullaan enintään terssin askeleella.
            assert abs(m.askeleet[-1]) <= 2
            assert len(m.askeleet) == len(m.tapahtumat) - 1
            # Fraasi ei ala tauolla, ja jokainen nuotti kuuluu johonkin rytmilohkoon.
            assert m.tapahtumat[0].alku == 0
            assert sorted(i for _, ind, _, _ in m.rytmiasiat for i in ind) == list(range(len(m.tapahtumat)))


def test_tahtilajit_avautuvat_ja_tayttyvat():
    t = Taito()
    assert t.tahtilajit() == ["4/4"]
    t.tasot["rytmi"] = 5
    assert set(t.tahtilajit()) == {"4/4", "3/4", "2/4", "6/8"}
    rng = random.Random(8)
    nahdyt = set()
    for _ in range(300):
        m = generaattori.melodiatehtava(t, generaattori.Asetukset(), rng)
        nahdyt.add(m.tahtilaji)
        _taynna(m)
        # Lohkot alkavat aina iskulta.
        isku = teoria.iskun_pituus(m.tahtilaji)
        assert all(a % isku in (0, 0.5, 1.0, 0.25, 0.75, 1.25, 1.5) for _, a, _ in m.tauot)
    assert nahdyt == {(4, 4), (3, 4), (2, 4), (6, 8)}
    # Käsin valittu tahtilaji toimii myös alkutasolla.
    m = generaattori.melodiatehtava(Taito(), generaattori.Asetukset(tahtilaji="6/8"), rng)
    assert m.tahtilaji == (6, 8) and m.iskuja == m.tahdit * 3.0
    _taynna(m)


def test_tauot_tulevat_vasta_taukotasolla():
    rng = random.Random(4)
    t = Taito(); t.tasot["rytmi"] = 2
    assert not any(generaattori.melodiatehtava(t, generaattori.Asetukset(tahtilaji="4/4"), rng).tauot
                   for _ in range(100))
    t.tasot["rytmi"] = 4
    assert any(generaattori.melodiatehtava(t, generaattori.Asetukset(tahtilaji="4/4"), rng).tauot
               for _ in range(100))


def test_uusi_savellaji_saa_helpomman_rytmin():
    """Yksi uusi asia kerrallaan: vasta avatussa sävellajissa ei tule vaikeimpia rytmejä."""
    t = Taito(); t.tasot.update(rytmi=6, savellaji=1)
    nimet = {b.nimi for b in generaattori._sallitut_lohkot(t, (4, 4), "G")}
    assert "four sixteenths" not in nimet and "two eighths" in nimet
    for _ in range(12):
        t.kirjaa("savellaji:G", True)
    assert "four sixteenths" in {b.nimi for b in generaattori._sallitut_lohkot(t, (4, 4), "G")}


def test_kadet_yhdessa():
    rng = random.Random(6)
    a = generaattori.Asetukset(nuottiavaimet=("treble", "bass"), kadet=True)
    t = Taito(); t.tasot.update(rytmi=4, kadet=3)
    tyypit = set()
    for _ in range(200):
        m = generaattori.melodiatehtava(t, a, rng)
        tyypit.add(m.kadet)
        _taynna(m)
        for e in m.tapahtumat:
            assert e.savelet == tuple(sorted(n for _, s, _ in e.osat for n in s))
            assert len(e.asiat) == len(e.osat)
            for av, s, _ in e.osat:
                alin, ylin = t.alue(av)
                assert all(alin <= n <= ylin for n in s)
        if m.kadet == "same":       # sama rytmi: jokaisessa kohdassa molemmat kädet
            assert all(len(e.osat) == 2 for e in m.tapahtumat)
        if m.kadet == "hold":       # vasen pitää: vasemmalla enintään kaksi ääntä tahdissa
            vasen = [e for e in m.tapahtumat if any(o[0] == "bass" for o in e.osat)]
            assert len(vasen) <= 2 * m.tahdit
    assert tyypit == {"same", "hold", "2v1", "free"}
    # Alussa vain sama rytmi.
    assert {generaattori.melodiatehtava(Taito(), a, rng).kadet for _ in range(20)} == {"same"}


def test_kadet_soivat_enimmakseen_hyvin_yhdessa():
    rng = random.Random(9)
    a = generaattori.Asetukset(nuottiavaimet=("treble", "bass"), kadet=True)
    t = Taito(); t.tasot.update(treble=1, bass=1)
    hyvat = kaikki = 0
    for _ in range(150):
        for e in generaattori.melodiatehtava(t, a, rng).tapahtumat[1:-1]:
            if len(e.osat) == 2:
                kaikki += 1
                hyvat += (e.savelet[1] - e.savelet[0]) % 12 in generaattori.KONSONANSSIT
    assert hyvat / kaikki > 0.75


# --- vaikeuden säätö, unohtaminen ja ennätykset ---------------------------------------------------

def test_virheputken_jalkeen_tulee_varmaa():
    t = Taito()
    for _ in range(6):
        t.kirjaa("helppo", True, 600)
        t.kirjaa("vaikea", False)
    assert t.tunnelma() == "normaali"
    for _ in range(3):
        t.kirjaa("vaikea", False)
    assert t.tunnelma() == "varma"
    rng = random.Random(1)
    otos = [t.arvo(["helppo", "vaikea", "uusi"], rng) for _ in range(300)]
    assert otos.count("helppo") > 240
    # Kontekstikirjaukset (laske=False) eivät vaikuta säätöön.
    t2 = Taito()
    for _ in range(5):
        t2.kirjaa("x", False, laske=False)
    assert t2.tunnelma() == "normaali" and t2.viimeiset == []


def test_onnistumisputken_jalkeen_tulee_uutta():
    t = Taito()
    for _ in range(8):
        t.kirjaa("tuttu", True, 600)
    assert t.tunnelma() == "uutta"
    assert t.paino("uusi") > 2.0


def test_unohtaminen_ja_kestavyys():
    paiva = 86400.0
    t = Taito()
    for i in range(5):
        t.kirjaa("a", True, 700, nyt=1000.0 + i)
    a = t.asia("a")
    # Heti perään toistettu ei juuri kasvata kestävyyttä: viikon päästä asia on unohtumassa.
    assert a.muistissa(1005.0 + 7 * paiva) < 0.2
    assert t.paino("a", nyt=1005.0 + 7 * paiva) > t.paino("a", nyt=1010.0) + 0.5
    # Kun se muistuu viikon tauon jälkeen, kestävyys kasvaa selvästi.
    t.kirjaa("a", True, 700, nyt=1005.0 + 7 * paiva)
    assert a.kesto_pv > 7 and a.muistissa(1005.0 + 14 * paiva) > 0.4
    # Virhe puolittaa.
    ennen = a.kesto_pv
    t.kirjaa("a", False, nyt=1005.0 + 14 * paiva)
    assert a.kesto_pv == ennen / 2


def test_oma_ennatys():
    t = Taito()
    tulokset = [t.kirjaa("a", True, ms) for ms in (1500, 1400, 1450, 1500, 1420, 1300, 1290, 1000)]
    # Ennätys ilmoitetaan vasta kuudennesta yrityksestä ja vain selvästä parannuksesta (yli 8 %).
    assert tulokset == [False, False, False, False, False, False, False, True]
    assert t.asia("a").paras_ms == 1000


def test_vanha_tallennus_muunnetaan():
    vanha = {"asiat": {"rytmi:1-1-0.5-0.5-1": {"n": 4, "oikein": 0.9, "aika_ms": 3000.0, "viimeksi": 3},
                       "nuotti:treble:60": {"n": 4, "oikein": 0.9, "aika_ms": 900.0, "viimeksi": 3}},
             "tasot": {"treble": 1, "bass": 0, "savellaji": 2, "rytmi": 3}, "kierros": 9}
    t = Taito.sanakirjasta(vanha)
    assert t.tasot["rytmi"] == 5 and t.tasot["kadet"] == 0
    assert list(t.asiat) == ["nuotti:treble:60"] and t.asia("nuotti:treble:60").paras_ms == 0
    # Uusi muoto säilyy sellaisenaan.
    assert Taito.sanakirjasta(t.sanakirjaksi()).tasot["rytmi"] == 5


def test_rytmitaso_avautuu_lohkoista():
    t = Taito()
    asiat = generaattori.tason_rytmiasiat(0)
    assert asiat == ["rytmi:whole note", "rytmi:half note"]
    for _ in range(4):
        for k in asiat:
            t.kirjaa(k, True)
    assert t.tarkista_tasot(["treble"], asiat) == ["New rhythms unlocked: Quarter notes"]


def test_paivakirja_ja_viikkotavoite():
    from pimputin import edistyminen
    p = edistyminen.Paivakirja()
    ma = 1766354400.0     # maanantai 22.12.2025 klo 00:00 Suomen aikaa on eri hetki eri koneilla:
    ma -= (edistyminen.time.localtime(ma).tm_wday) * 86400   # siirrytään saman viikon maanantaihin
    for i in range(12):
        p.kirjaa_tehtava(ma + 3600 + i * 20, "note", 1, 1)
    for i in range(12):
        p.kirjaa_tehtava(ma + 2 * 86400 + 3600 + i * 20, "melody", 5, 8)
    p.kirjaa_tehtava(ma + 3 * 86400 + 3600, "note", 1, 1)          # yksi tehtävä ei riitä päiväksi
    assert len(p.sessiot) == 3 and p.sessiot[1]["oikein"] == 60 and p.sessiot[1]["kohtia"] == 96
    assert p.viikon_paivat(ma + 3 * 86400 + 7200) == [True, False, True, False, False, False, False]
    assert p.harjoituspaivia() == 2
    assert p.viime_paivat(ma + 3 * 86400 + 7200, 4) == [12, 0, 12, 1]
    # Puolen tunnin tauko aloittaa uuden kerran samana päivänä.
    p.kirjaa_tehtava(ma + 3 * 86400 + 3600 + 1900, "note", 1, 1)
    assert len(p.sessiot) == 4


def test_paras_parannus():
    from pimputin import edistyminen
    t = Taito()
    for _ in range(3):
        t.kirjaa("nuotti:treble:60", True, 2400)
        t.kirjaa("nuotti:treble:62", True, 1000)
    alussa = {k: (a.n, a.oikein, a.aika_ms) for k, a in t.asiat.items()}
    for _ in range(4):
        t.kirjaa("nuotti:treble:60", True, 900)
        t.kirjaa("nuotti:treble:62", True, 950)
    k, ennen, nyt = edistyminen.paras_parannus(alussa, t)
    assert k == "nuotti:treble:60" and ennen > nyt + 500


def test_loki(tmp_path):
    p = tmp_path / "loki.jsonl"
    tallennus.lisaa_lokiin(p, [{"t": 1, "asia": "a", "ok": True}])
    tallennus.lisaa_lokiin(p, [{"t": 2, "asia": "b", "ok": False}])
    with open(p, "a", encoding="utf-8") as f:
        f.write('{"t": 3, "asia"')                 # kesken jäänyt kirjoitus
    assert [r["asia"] for r in tallennus.lue_loki(p)] == ["a", "b"]


# --- oikeat katkelmat -----------------------------------------------------------------------------

def test_katkelmat_latautuvat_ja_tayttavat_tahdit():
    from pimputin import kappaleet
    kaikki = kappaleet.lataa()
    assert len(kaikki) >= 60 and len({k.tunnus for k in kaikki}) == len(kaikki)
    for k in kaikki:
        ruudut = kappaleet.tehtavat(k, ("treble", "bass"))
        assert sum(r.tahdit for r in ruudut) == k.tahteja
        for r in ruudut:
            _taynna(r)
            assert r.tila == "piece" and r.nimi
            for e in r.tapahtumat:
                assert e.savelet and all(n in r.kirjoitus for n in e.savelet)
    # Vain toinen käsi, jos vain sen nuottiavain on päällä.
    r = kappaleet.tehtavat(kaikki[0], ("bass",))[0]
    assert {o[0] for e in r.tapahtumat for o in r.osat(e)} == {"bass"}


def test_katkelmat_avautuvat_taitojen_mukaan():
    from pimputin import kappaleet
    kaikki = kappaleet.lataa()
    t = Taito()
    alussa = kappaleet.avoinna(kaikki, t)
    assert len(alussa) >= kappaleet.AINA_AUKI
    t.tasot.update(rytmi=2, savellaji=3)
    assert len(kappaleet.avoinna(kaikki, t)) > len(alussa) + 10
    t.tasot.update(rytmi=7, savellaji=14)
    assert len(kappaleet.avoinna(kaikki, t)) == len(kaikki)


def test_kirjoitusasu_sailyy():
    midi, p = teoria.nimesta("Bb3", "C")
    assert midi == 58 and p.etumerkki == "b" and p.diatoninen == 3 * 7 + 6
    assert teoria.nimesta("Bb3", "F")[1].etumerkki is None        # sävellajin oma alennus
    assert teoria.nimesta("B3", "F")[1].etumerkki == "n"          # palautusmerkki
    assert teoria.nimesta("F#4", "C")[0] == 66 and teoria.nimesta("F##4", "C") is None


def test_taukojen_taytto():
    from pimputin import kappaleet
    assert kappaleet._taukoja(0, 4, (4, 4)) == [(0, 4.0)]                       # koko tahdin tauko
    assert kappaleet._taukoja(1, 4, (4, 4)) == [(1, 1.0), (2, 2.0)]
    assert kappaleet._taukoja(0.5, 2, (4, 4)) == [(0.5, 0.5), (1.0, 1.0)]
    assert kappaleet._taukoja(3, 6, (4, 4)) == [(3, 1.0), (4, 2.0)]             # ei tahtiviivan yli
    assert kappaleet._taukoja(1.5, 3, (6, 8)) == [(1.5, 1.5)]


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


def test_rytmiarvio_kaksi_katta():
    """Kahden sävelen kohta on oikein vasta, kun molemmat on soitettu; ajoitus ensimmäisestä."""
    teht = _tehtava([(48, 60), (62,)])
    a = arvio.RytmiArvio(teht, 60, 1000)
    r = a.nuotti_alas(60, 1020)
    assert r.ajoitus == "ok" and not r.oikein
    r = a.nuotti_alas(48, 1045)
    assert r.oikein and r.indeksi == 0 and set(r.soitetut) == {48, 60}
    assert a.nuotti_alas(62, 2000).oikein and a.valmis
