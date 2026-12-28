// Työpajan logiikan testit: malli, tallennus, sointumerkit, äänen laskenta ja tutor-teksti.
#include "harmonia/sointu.h"
#include "kappale.h"
#include "paaikkuna.h"
#include "trackeri.h"
#include "sointumerkki.h"
#include "syntetisaattori.h"
#include "tutorteksti.h"

#include <QJsonDocument>
#include <QLineEdit>
#include <QTemporaryDir>
#include <QtTest>

#include <cmath>

using namespace paja;

class Testit : public QObject
{
    Q_OBJECT
private slots:
    void kirjoitusasuSavellajinMukaan()
    {
        Kappale k;
        k.perus = QStringLiteral("D");
        QCOMPARE(QString::fromStdString(kirjoita(61, k.savellaji())->nimi()), QStringLiteral("C#4"));   // asteikon sävel
        QCOMPARE(QString::fromStdString(kirjoita(63, k.savellaji())->nimi()), QStringLiteral("D#4"));   // ylennyssävellaji
        k.perus = QStringLiteral("F");
        QCOMPARE(QString::fromStdString(kirjoita(70, k.savellaji())->nimi()), QStringLiteral("Bb4"));
        QCOMPARE(QString::fromStdString(kirjoita(61, k.savellaji())->nimi()), QStringLiteral("Db4"));   // alennussävellaji
        k.perus = QStringLiteral("A");
        k.asteikko = harmonia::Asteikko::harmoninen_molli;
        QCOMPARE(QString::fromStdString(kirjoita(68, k.savellaji())->nimi()), QStringLiteral("G#4"));   // johtosävel
        // Jokainen MIDI-sävel saa jonkin kirjoitusasun, ja se soi oikealta korkeudelta.
        for (int midi = 0; midi <= 127; ++midi) {
            const auto s = kirjoita(midi, k.savellaji());
            QVERIFY(s.has_value());
            QCOMPARE(s->midi(), midi);
        }
    }

    void nuotitJaKatkot()
    {
        Kappale k;
        k.asetaNuotti(0, *harmonia::savel_nimesta("C5"));
        k.asetaNuotti(4, *harmonia::savel_nimesta("E5"));
        k.asetaKatko(6);
        k.asetaNuotti(60, *harmonia::savel_nimesta("G5"));
        const auto n = k.nuotit();
        QCOMPARE(int(n.size()), 3);
        QCOMPARE(n[0].kesto, 4);           // seuraavaan nuottiin asti
        QCOMPARE(n[1].kesto, 2);           // katkoon asti
        QCOMPARE(n[2].kesto, 4);           // kappaleen loppuun asti
        k.asetaTahteja(2);                 // lyhennys pudottaa lopun
        QCOMPARE(int(k.nuotit().size()), 2);
        QCOMPARE(k.rivit(), 32);
    }

    void sointujaksot()
    {
        Kappale k;
        k.asetaSointu(0, 0, QStringLiteral("C"));
        k.asetaSointu(0, 8, QStringLiteral(" Am7 "));       // välit siistitään
        k.asetaSointu(0, 12, SOINTUKATKO);
        const auto j = k.jaksot(0);
        QCOMPARE(int(j.size()), 2);
        QCOMPARE(j[0].kesto, 8);
        QCOMPARE(j[1].merkki, QStringLiteral("Am7"));
        QCOMPARE(j[1].kesto, 4);
    }

    void tallennusEdestakaisin()
    {
        Kappale k = esimerkki();
        k.asetaKatko(14);
        k.asetaSointu(1, 60, SOINTUKATKO);
        const QJsonObject json = k.jsoniksi();
        QString virhe;
        const auto takaisin = Kappale::jsonista(QJsonDocument::fromJson(QJsonDocument(json).toJson()).object(), &virhe);
        QVERIFY2(takaisin.has_value(), qPrintable(virhe));
        QCOMPARE(takaisin->jsoniksi(), json);
        QCOMPARE(int(takaisin->nuotit().size()), int(k.nuotit().size()));
        QCOMPARE(takaisin->versiot[1].muistiinpanot, k.versiot[1].muistiinpanot);
        // Rajapinnan muoto: ajat neljäsosina murtolukuina, sävelet kirjoitettuina.
        const QJsonObject eka = json.value(QStringLiteral("melodia")).toArray().first().toObject();
        QCOMPARE(eka.value(QStringLiteral("savel")).toString(), QStringLiteral("E5"));
        QCOMPARE(eka.value(QStringLiteral("kesto")).toString(), QStringLiteral("1/2"));
    }

    void virheellinenTiedostoHylataan()
    {
        QVERIFY(!Kappale::jsonista(QJsonObject{{QStringLiteral("muoto"), 99}}).has_value());
        QJsonObject json = esimerkki().jsoniksi();
        QJsonArray mel = json.value(QStringLiteral("melodia")).toArray();
        QJsonObject huono = mel.first().toObject();
        huono[QStringLiteral("savel")] = QStringLiteral("H4");            // suomalainen H ei ole kelvollinen nimi
        mel[0] = huono;
        json[QStringLiteral("melodia")] = mel;
        QString virhe;
        QVERIFY(!Kappale::jsonista(json, &virhe).has_value());
        QVERIFY(virhe.contains(QStringLiteral("H4")));
    }

    void murtoluvut()
    {
        QCOMPARE(murtona(6), QStringLiteral("3/2"));
        QCOMPARE(murtona(8), QStringLiteral("2"));
        QCOMPARE(murtona(1), QStringLiteral("1/4"));
        QCOMPARE(riveiksi(QStringLiteral("3/2")), 6);
        QCOMPARE(riveiksi(QStringLiteral("0")), 0);
        QCOMPARE(riveiksi(QStringLiteral("1/3")), -1);                    // trioli ei mahdu ruudukkoon
        QCOMPARE(riveiksi(QStringLiteral("x")), -1);
    }

    void sointumerkit()
    {
        auto nimet = [](const QString &merkki) {
            QStringList tulos;
            const auto s = jasennaSointu(merkki);
            if (s)
                for (const auto &l : s->savelet)
                    tulos << QString::fromStdString(l.nimi());
            return tulos.join(QLatin1Char(' '));
        };
        QCOMPARE(nimet(QStringLiteral("C")), QStringLiteral("C E G"));
        QCOMPARE(nimet(QStringLiteral("Am7/G")), QStringLiteral("A C E G"));
        QCOMPARE(QString::fromStdString(jasennaSointu(QStringLiteral("Am7/G"))->basso->nimi()), QStringLiteral("G"));
        QCOMPARE(nimet(QStringLiteral("F#dim7")), QStringLiteral("F# A C Eb"));
        QCOMPARE(nimet(QStringLiteral("C7#9")), QStringLiteral("C E G Bb D#"));
        QCOMPARE(nimet(QStringLiteral("Fmaj7#11")), QStringLiteral("F A C E B"));
        QCOMPARE(nimet(QStringLiteral("Bbm")), QStringLiteral("Bb Db F"));
        QCOMPARE(nimet(QStringLiteral("Ebaug")), QStringLiteral("Eb G B"));
        QCOMPARE(nimet(QStringLiteral("C6/9")), QStringLiteral("C E G A D"));       // malli, ei basso
        QCOMPARE(nimet(QStringLiteral("Dm11")), QStringLiteral("D F A C E G"));
        QCOMPARE(nimet(QStringLiteral("CM7")), nimet(QStringLiteral("Cmaj7")));     // rinnakkainen kirjoitustapa
        for (const QString &huono : {QStringLiteral("Hm"), QStringLiteral("C7xyz"), QStringLiteral(""),
                                     QStringLiteral("Am/"), QStringLiteral("Am/X"), QStringLiteral("c")})
            QVERIFY2(!jasennaSointu(huono).has_value(), qPrintable(huono));
    }

    void kaikkiMallitKaikillaPohjilla()
    {
        const QStringList mallit = {"5", "", "m", "dim", "aug", "sus2", "sus4", "6", "m6", "7", "maj7", "m7", "mMaj7",
                                    "m7b5", "dim7", "aug7", "augMaj7", "7sus4", "add9", "madd9", "6/9", "9", "maj9",
                                    "m9", "7b9", "7#9", "11", "13", "maj7#11", "m11"};
        QCOMPARE(mallit.size(), 30);
        for (const QString &pohja : {QStringLiteral("C"), QStringLiteral("F#"), QStringLiteral("Bb"), QStringLiteral("E")}) {
            for (const QString &malli : mallit) {
                const auto s = jasennaSointu(pohja + malli);
                QVERIFY2(s.has_value(), qPrintable(pohja + malli));
                const auto savelet = asettele(*s);
                QCOMPARE(savelet.size(), s->savelet.size() + 1);      // basso + soinnun sävelet
                QVERIFY(savelet.front() < 48);                        // basso alimpana
                for (std::size_t i = 1; i < savelet.size(); ++i)
                    QCOMPARE(savelet[i] % 12, s->savelet[i - 1].numero());
            }
        }
    }

    void jasenninVastaaHarmoniaydinta()
    {
        // Väliaikaisen jäsentimen pitää antaa samat kirjoitetut sävelluokat kuin ytimen Sointu.
        int verrattu = 0;
        for (const char *pohja : {"C", "Db", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"}) {
            const auto perus = luokkaNimesta(QString::fromLatin1(pohja));
            QVERIFY(perus.has_value());
            for (const harmonia::SointumallinTiedot &tiedot : harmonia::sointumallit()) {
                const QString merkki = QString::fromLatin1(pohja)
                    + QString::fromUtf8(tiedot.paate.data(), qsizetype(tiedot.paate.size()));
                const auto ydin = harmonia::Sointu::luo(*perus, tiedot.malli);
                const auto oma = jasennaSointu(merkki);
                QVERIFY2(oma.has_value(), qPrintable(merkki));
                if (!ydin)
                    continue;      // ydin hylkää kirjoitusasut, jotka vaatisivat kolmoisetumerkkejä
                QStringList a, b;
                for (const auto &l : ydin->savelluokat())
                    a << QString::fromStdString(l.nimi());
                for (const auto &l : oma->savelet)
                    b << QString::fromStdString(l.nimi());
                QVERIFY2(a == b, qPrintable(merkki + ": " + a.join(' ') + " / " + b.join(' ')));
                QCOMPARE(QString::fromStdString(ydin->merkki()), merkki);
                ++verrattu;
            }
        }
        QVERIFY(verrattu >= 340);
    }

    void melodianRooli()
    {
        const auto am7 = *jasennaSointu(QStringLiteral("Am7"));
        QCOMPARE(rooli(am7, *harmonia::savel_nimesta("A4")), QStringLiteral("root"));
        QCOMPARE(rooli(am7, *harmonia::savel_nimesta("C5")), QStringLiteral("3rd"));
        QCOMPARE(rooli(am7, *harmonia::savel_nimesta("G4")), QStringLiteral("7th"));
        QCOMPARE(rooli(am7, *harmonia::savel_nimesta("D5")), QStringLiteral("non-chord tone"));
        QCOMPARE(rooli(*jasennaSointu(QStringLiteral("Cadd9")), *harmonia::savel_nimesta("D5")), QStringLiteral("9th"));
    }

    void aaniLasketaan()
    {
        const Kappale k = esimerkki();
        const auto a = aanet(k, 0);
        QVERIFY(a.size() > k.nuotit().size());                        // melodia + sointujen äänet
        QCOMPARE(aanet(k, -1).size(), k.nuotit().size());            // pelkkä melodia
        std::vector<float> puskuri(NAYTETAAJUUS);
        renderoi(a, 0, int(puskuri.size()), puskuri.data());
        float huippu = 0, summa = 0;
        for (float x : puskuri) {
            huippu = std::max(huippu, std::abs(x));
            summa += std::abs(x);
        }
        QVERIFY(huippu > 0.05f);                                       // soi
        QVERIFY(huippu < 1.0f);                                        // ei leikkaudu
        QVERIFY(summa / puskuri.size() > 0.01f);
        // Sama syöte antaa saman tuloksen, myös eri kokoisina paloina.
        std::vector<float> toinen(NAYTETAAJUUS);
        renderoi(a, 0, 1000, toinen.data());
        renderoi(a, 1000, NAYTETAAJUUS - 1000, toinen.data() + 1000);
        QCOMPARE(toinen, puskuri);
        // Tyhjä kappale on hiljaa.
        renderoi(aanet(Kappale(), 0), 0, 1000, puskuri.data());
        for (int i = 0; i < 1000; ++i)
            QCOMPARE(puskuri[i], 0.0f);
    }

    void silmukkaKiertaa()
    {
        const auto a = aanet(esimerkki(), 0);
        const long long silmukka = 20000;
        float eka[100], toka[100];
        renderoi(a, 500, 100, eka, silmukka);
        renderoi(a, 500 + silmukka * 3, 100, toka, silmukka);
        for (int i = 0; i < 100; ++i)
            QCOMPARE(eka[i], toka[i]);
    }

    void tutortekstiKertooRoolit()
    {
        const QString t = tutorteksti(esimerkki());
        QVERIFY(t.contains(QStringLiteral("Key: C major")));
        QVERIFY(t.contains(QStringLiteral("Version \"Borrowed\"")));
        QVERIFY(t.contains(QStringLiteral("1.1: E5, 1/2")));
        QVERIFY(t.contains(QStringLiteral("E5 = 5th")));              // E on Am7:n kvintti
        QVERIFY(t.contains(QStringLiteral("My notes: Softer")));
        // Kehittäjän päätös 18.12.2026: tutor ei sävellä eikä ehdota vaihtoehtoja pyytämättä.
        QVERIFY(t.contains(QStringLiteral("not a composer")));
        QVERIFY(!t.contains(QStringLiteral("Suggest")));
    }

    // --- Käyttöliittymä: näppäily menee malliin asti ---

    void nuottienKirjoitusNappaimistolla()
    {
        Paaikkuna w;
        w.asetaKappale(Kappale());
        w.show();
        QVERIFY(QTest::qWaitForWindowActive(&w));
        Trackeri *t = w.trackeri();
        t->setFocus();
        QTest::keyClick(t, Qt::Key_Q);                 // ylärivi: valittu oktaavi + 1
        QTest::keyClick(t, Qt::Key_X);                 // alarivi: D valitussa oktaavissa
        QTest::keyClick(t, Qt::Key_1);                 // katko
        const auto n = w.kappale().nuotit();
        QCOMPARE(int(n.size()), 2);
        QCOMPARE(QString::fromStdString(n[0].savel.nimi()), QStringLiteral("C5"));
        QCOMPARE(QString::fromStdString(n[1].savel.nimi()), QStringLiteral("D4"));
        QCOMPARE(n[1].alku, 2);                        // askel 2 riviä
        QCOMPARE(n[1].kesto, 2);                       // katko rivillä 4
        QCOMPARE(t->rivi(), 6);
        QTest::keyClick(t, Qt::Key_Z, Qt::ControlModifier);       // kumoa katko
        QCOMPARE(w.kappale().nuotit()[1].kesto, 62);
        QTest::keyClick(t, Qt::Key_Y, Qt::ControlModifier);
        QCOMPARE(w.kappale().nuotit()[1].kesto, 2);
    }

    void soinnunKirjoitusJaVersiot()
    {
        Paaikkuna w;
        w.asetaKappale(Kappale());
        w.show();
        QVERIFY(QTest::qWaitForWindowActive(&w));
        Trackeri *t = w.trackeri();
        t->setFocus();
        t->asetaKursori(0, 1);
        QTest::keyClick(t, 'd');                       // kirjoitus avaa kentän; pieni alkukirjain korjataan
        auto *kentta = t->findChild<QLineEdit *>();
        QVERIFY(kentta && kentta->isVisible());
        QTest::keyClicks(kentta, QStringLiteral("m7"));
        QTest::keyClick(kentta, Qt::Key_Return);
        QCOMPARE(w.kappale().versiot[0].soinnut[0], QStringLiteral("Dm7"));
        QTest::keyClick(t, 'G');                       // Esc peruu
        QTest::keyClick(kentta, Qt::Key_Escape);
        QCOMPARE(w.kappale().versiot[0].soinnut[0], QStringLiteral("Dm7"));
        QTest::keyClick(t, Qt::Key_D, Qt::ControlModifier);       // kopio versiosta
        QCOMPARE(int(w.kappale().versiot.size()), 2);
        QCOMPARE(w.kappale().versiot[1].soinnut[0], QStringLiteral("Dm7"));
        QCOMPARE(w.versio(), 1);
        QTest::keyClick(&w, Qt::Key_F1);
        QCOMPARE(w.versio(), 0);
        QTest::keyClick(t, Qt::Key_Delete);
        QVERIFY(w.kappale().versiot[1].soinnut[0].isEmpty() || w.kappale().versiot[0].soinnut[0].isEmpty());
    }

    void tallennusJaAvaus()
    {
        QTemporaryDir kansio;
        const QString polku = kansio.filePath(QStringLiteral("koe.paja.json"));
        Paaikkuna w;
        w.asetaKappale(esimerkki());
        QVERIFY(w.tallenna(polku));
        Paaikkuna toinen;
        QVERIFY(toinen.avaa(polku));
        QCOMPARE(toinen.kappale().jsoniksi(), esimerkki().jsoniksi());
        QVERIFY(!toinen.avaa(kansio.filePath(QStringLiteral("eiole.json"))));
    }
};

int main(int argc, char *argv[])
{
    QApplication app(argc, argv);
    // Testit eivät saa lukea tai sotkea oikean ohjelman asetuksia.
    QApplication::setOrganizationName(QStringLiteral("Tyopaja-testit"));
    QApplication::setApplicationName(QStringLiteral("Tyopaja"));
    Testit testit;
    return QTest::qExec(&testit, argc, argv);
}
#include "testit.moc"
