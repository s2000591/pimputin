#include "paaikkuna.h"

#include "pianorulla.h"
#include "soitin.h"
#include "sointumerkki.h"
#include "trackeri.h"
#include "tutorteksti.h"
#include "versio.h"

#include <QApplication>
#include <QClipboard>
#include <QCloseEvent>
#include <QComboBox>
#include <QFile>
#include <QFileDialog>
#include <QFileInfo>
#include <QInputDialog>
#include <QJsonDocument>
#include <QLabel>
#include <QMenuBar>
#include <QMessageBox>
#include <QPlainTextEdit>
#include <QSettings>
#include <QSpinBox>
#include <QSplitter>
#include <QStatusBar>
#include <QTimer>
#include <QToolBar>
#include <QVBoxLayout>

namespace paja {

namespace {
const char *SUODATIN = "Workshop files (*.paja.json);;All files (*)";
// Sävellajin perussävelet valikossa (kvinttiympyrän tavalliset kirjoitusasut).
const char *PERUKSET[] = {"C", "G", "D", "A", "E", "B", "F#", "C#", "F", "Bb", "Eb", "Ab", "Db", "Gb"};
// "the 3rd", mutta "a non-chord tone".
QString roolilause(const QString &rooli)
{
    return rooli.startsWith(QStringLiteral("non")) ? QStringLiteral("a ") + rooli : QStringLiteral("the ") + rooli;
}
}

Paaikkuna::Paaikkuna(QWidget *parent) : QMainWindow(parent)
{
    trackeri_ = new Trackeri(this);
    rulla_ = new Pianorulla(this);
    muistiinpanot_ = new QPlainTextEdit(this);
    muistiinpanot_->setPlaceholderText(QStringLiteral("Your own words: what does this version sound like, and why?"));
    muistiinpanoOtsikko_ = new QLabel(this);
    soitin_ = new Soitin(this);

    auto *oikea = new QWidget(this);
    auto *asettelu = new QVBoxLayout(oikea);
    asettelu->setContentsMargins(8, 8, 8, 8);
    asettelu->addWidget(rulla_, 3);
    asettelu->addWidget(muistiinpanoOtsikko_);
    asettelu->addWidget(muistiinpanot_, 1);

    auto *jakaja = new QSplitter(this);
    jakaja->addWidget(trackeri_);
    jakaja->addWidget(oikea);
    jakaja->setStretchFactor(0, 2);
    jakaja->setStretchFactor(1, 3);
    setCentralWidget(jakaja);

    rakennaTyokalurivi();
    rakennaValikot();

    trackeri_->muokkaa = [this](const std::function<void(Kappale &)> &m) { muokkaa(m); };
    connect(trackeri_, &Trackeri::kursoriMuuttui, this, [this] {
        rulla_->asetaKursoririvi(trackeri_->rivi());
        paivitaTila();
    });
    connect(trackeri_, &Trackeri::versioValittu, this, &Paaikkuna::valitseVersio);
    connect(trackeri_, &Trackeri::oktaaviMuuttui, this, [this](int o) {
        oktaavi_->setText(QStringLiteral("  Octave %1  (/ and *)  ").arg(o));
    });
    connect(rulla_, &Pianorulla::riviValittu, this, [this](int rivi) {
        trackeri_->asetaKursori(rivi, trackeri_->sarake());
        trackeri_->setFocus();
    });
    // Muistiinpanot tallentuvat malliin, kun kenttä menettää kohdistuksen tai versio vaihtuu.
    connect(muistiinpanot_, &QPlainTextEdit::textChanged, this, [this] {
        if (paivitetaan_ || versio_ >= int(kappale_.versiot.size()))
            return;
        kappale_.versiot[versio_].muistiinpanot = muistiinpanot_->toPlainText();
        paivitaOtsikko();
    });

    ajastin_ = new QTimer(this);
    ajastin_->setInterval(30);
    connect(ajastin_, &QTimer::timeout, this, [this] {
        const double rivi = soitin_->soi() ? soitin_->rivi() : -1;
        trackeri_->asetaToistorivi(rivi);
        rulla_->asetaToistorivi(rivi);
    });

    QSettings asetukset;
    restoreGeometry(asetukset.value(QStringLiteral("ikkuna")).toByteArray());
    const QString viimeisin = asetukset.value(QStringLiteral("viimeisin")).toString();
    if (viimeisin.isEmpty() || !avaa(viimeisin))
        asetaKappale(esimerkki());
    if (!soitin_->aaniKaytossa())
        statusBar()->showMessage(QStringLiteral("No audio device found: playback is silent."), 8000);
    trackeri_->setFocus();
}

Paaikkuna::~Paaikkuna()
{
    // Ikkunan sulkeutuessa kesken sointumerkin kirjoituksen tracker yrittäisi vielä tallentaa
    // muutoksen malliin, jota ei enää ole.
    trackeri_->muokkaa = nullptr;
}

void Paaikkuna::rakennaTyokalurivi()
{
    QToolBar *rivi = addToolBar(QStringLiteral("Main"));
    rivi->setMovable(false);
    soita_ = rivi->addAction(QStringLiteral("▶ Play  (Space)"));
    connect(soita_, &QAction::triggered, this, &Paaikkuna::soitaTaiPysayta);
    rivi->addSeparator();

    auto lisaaOtsikko = [rivi](const QString &teksti) { rivi->addWidget(new QLabel(QStringLiteral("  %1 ").arg(teksti))); };
    lisaaOtsikko(QStringLiteral("Tempo"));
    tempo_ = new QSpinBox(this);
    tempo_->setRange(30, 300);
    tempo_->setSuffix(QStringLiteral(" BPM"));
    rivi->addWidget(tempo_);
    connect(tempo_, &QSpinBox::valueChanged, this, [this](int v) {
        if (!paivitetaan_)
            muokkaa([v](Kappale &k) { k.tempo = v; });
    });

    lisaaOtsikko(QStringLiteral("Key"));
    perus_ = new QComboBox(this);
    for (const char *p : PERUKSET)
        perus_->addItem(QString::fromLatin1(p));
    rivi->addWidget(perus_);
    asteikko_ = new QComboBox(this);
    for (const QString &nimi : asteikkojenNimet())
        asteikko_->addItem(asteikonNayttonimi(*asteikkoNimesta(nimi)));
    rivi->addWidget(asteikko_);
    auto savellajiMuuttui = [this] {
        if (paivitetaan_)
            return;
        const QString perus = perus_->currentText();
        const auto asteikko = asteikkoNimesta(asteikkojenNimet().value(asteikko_->currentIndex()));
        muokkaa([=](Kappale &k) {
            k.perus = perus;
            k.asteikko = asteikko.value_or(harmonia::Asteikko::duuri);
        });
        if (!kappale_.savellaji())
            statusBar()->showMessage(QStringLiteral("That key needs more than seven sharps or flats; "
                                                    "new notes are spelled without a key."), 6000);
    };
    connect(perus_, &QComboBox::currentIndexChanged, this, savellajiMuuttui);
    connect(asteikko_, &QComboBox::currentIndexChanged, this, savellajiMuuttui);

    lisaaOtsikko(QStringLiteral("Bars"));
    tahdit_ = new QSpinBox(this);
    tahdit_->setRange(1, 64);
    rivi->addWidget(tahdit_);
    connect(tahdit_, &QSpinBox::valueChanged, this, [this](int v) {
        if (!paivitetaan_)
            muokkaa([v](Kappale &k) { k.asetaTahteja(v); });
    });

    lisaaOtsikko(QStringLiteral("Step"));
    askel_ = new QSpinBox(this);
    askel_->setRange(0, 16);
    askel_->setValue(2);
    askel_->setToolTip(QStringLiteral("How many rows the cursor moves after a note (2 = eighth notes)"));
    rivi->addWidget(askel_);
    connect(askel_, &QSpinBox::valueChanged, this, [this](int v) { trackeri_->asetaAskel(v); });

    oktaavi_ = new QLabel(QStringLiteral("  Octave 4  (/ and *)  "), this);
    rivi->addWidget(oktaavi_);
    // Säätimet eivät saa viedä näppäimistöä trackerilta.
    for (QWidget *w : {static_cast<QWidget *>(tempo_), static_cast<QWidget *>(tahdit_), static_cast<QWidget *>(askel_),
                       static_cast<QWidget *>(perus_), static_cast<QWidget *>(asteikko_)})
        w->setFocusPolicy(Qt::ClickFocus);
}

void Paaikkuna::rakennaValikot()
{
    QMenu *tiedosto = menuBar()->addMenu(QStringLiteral("&File"));
    tiedosto->addAction(QStringLiteral("&New"), QKeySequence::New, this, [this] {
        if (varmistaTallennus())
            asetaKappale(Kappale());
    });
    tiedosto->addAction(QStringLiteral("New from &example"), this, [this] {
        if (varmistaTallennus())
            asetaKappale(esimerkki());
    });
    tiedosto->addAction(QStringLiteral("&Open…"), QKeySequence::Open, this, [this] {
        if (!varmistaTallennus())
            return;
        const QString polku = QFileDialog::getOpenFileName(this, QStringLiteral("Open"), QString(), QString::fromLatin1(SUODATIN));
        if (!polku.isEmpty() && !avaa(polku))
            QMessageBox::warning(this, QStringLiteral("Open"), QStringLiteral("Could not read the file."));
    });
    tiedosto->addAction(QStringLiteral("&Save"), QKeySequence::Save, this, [this] {
        polku_.isEmpty() ? tallennaNimella() : void(tallenna(polku_));
    });
    tiedosto->addAction(QStringLiteral("Save &as…"), QKeySequence(Qt::CTRL | Qt::SHIFT | Qt::Key_S), this, &Paaikkuna::tallennaNimella);
    tiedosto->addSeparator();
    tiedosto->addAction(QStringLiteral("&Quit"), QKeySequence::Quit, this, &QWidget::close);

    QMenu *muokkaus = menuBar()->addMenu(QStringLiteral("&Edit"));
    muokkaus->addAction(QStringLiteral("&Undo"), QKeySequence::Undo, this, &Paaikkuna::kumoa);
    muokkaus->addAction(QStringLiteral("&Redo"), QKeySequence(Qt::CTRL | Qt::Key_Y), this, &Paaikkuna::teeUudelleen);

    QMenu *versiot = menuBar()->addMenu(QStringLiteral("&Version"));
    versiot->addAction(QStringLiteral("&New empty version"), QKeySequence(Qt::CTRL | Qt::Key_T), this, [this] { uusiVersio(false); });
    versiot->addAction(QStringLiteral("&Duplicate this version"), QKeySequence(Qt::CTRL | Qt::Key_D), this, [this] { uusiVersio(true); });
    versiot->addAction(QStringLiteral("&Rename…"), QKeySequence(Qt::CTRL | Qt::Key_R), this, &Paaikkuna::nimeaVersio);
    versiot->addAction(QStringLiteral("De&lete"), this, &Paaikkuna::poistaVersio);

    QMenu *tutor = menuBar()->addMenu(QStringLiteral("&Tutor"));
    tutor->addAction(QStringLiteral("&Copy for tutor"), QKeySequence(Qt::CTRL | Qt::SHIFT | Qt::Key_C), this, &Paaikkuna::kopioiTutorille);

    QMenu *ohje = menuBar()->addMenu(QStringLiteral("&Help"));
    ohje->addAction(QStringLiteral("&Keys"), this, [this] {
        QMessageBox::information(this, QStringLiteral("Keys"), QStringLiteral(
            "Melody column\n"
            "  Z S X D C V G B H N J M ,   notes, lower octave\n"
            "  Q 2 W 3 E R 5 T 6 Y 7 U I 9 O 0 P   notes, upper octave\n"
            "  1 or A   note off\n"
            "  / and *   octave down / up (numpad works best)\n\n"
            "Chord columns\n"
            "  Type a chord symbol (Am7, Fmaj7#11, G7/B) and press Enter\n"
            "  -   silence until the next chord\n"
            "  Enter or double-click   edit the chord under the cursor\n\n"
            "Everywhere\n"
            "  Space   play / stop from the cursor's bar\n"
            "  F1–F8   switch the sounding version, also during playback\n"
            "  Arrows, Tab, Page Up/Down, Home, End   move\n"
            "  Delete   clear a cell\n"
            "  Ctrl+T / Ctrl+D   new / duplicate version\n"
            "  Ctrl+Shift+C   copy everything as text for a tutor"));
    });
    ohje->addAction(QStringLiteral("&About"), this, [this] {
        QMessageBox::about(this, QStringLiteral("About"),
                           QStringLiteral("Työpaja %1\nHarmonisation workshop: one melody, many harmonisations.")
                               .arg(QStringLiteral(TYOPAJA_VERSIO)));
    });
}

void Paaikkuna::asetaKappale(const Kappale &kappale, const QString &polku)
{
    soitin_->pysayta();
    ajastin_->stop();
    kappale_ = kappale;
    tallennettu_ = kappale;
    polku_ = polku;
    kumottavat_.clear();
    uudelleen_.clear();
    versio_ = 0;
    trackeri_->asetaKappale(&kappale_);
    rulla_->asetaKappale(&kappale_);
    trackeri_->asetaKursori(0, 0);
    paivitaKaikki();
}

bool Paaikkuna::avaa(const QString &polku)
{
    QFile f(polku);
    if (!f.open(QIODevice::ReadOnly))
        return false;
    const QJsonDocument doc = QJsonDocument::fromJson(f.readAll());
    const auto k = Kappale::jsonista(doc.object());
    if (!k)
        return false;
    asetaKappale(*k, polku);
    QSettings().setValue(QStringLiteral("viimeisin"), polku);
    return true;
}

bool Paaikkuna::tallenna(const QString &polku)
{
    // Ensin väliaikaistiedostoon, jotta kesken jäänyt kirjoitus ei riko vanhaa tiedostoa.
    const QString tmp = polku + QStringLiteral(".tmp");
    QFile f(tmp);
    if (!f.open(QIODevice::WriteOnly | QIODevice::Truncate))
        return false;
    f.write(QJsonDocument(kappale_.jsoniksi()).toJson());
    f.close();
    QFile::remove(polku);
    if (!QFile::rename(tmp, polku))
        return false;
    polku_ = polku;
    tallennettu_ = kappale_;
    QSettings().setValue(QStringLiteral("viimeisin"), polku);
    paivitaOtsikko();
    statusBar()->showMessage(QStringLiteral("Saved %1").arg(QFileInfo(polku).fileName()), 3000);
    return true;
}

void Paaikkuna::tallennaNimella()
{
    QString polku = QFileDialog::getSaveFileName(this, QStringLiteral("Save as"), polku_, QString::fromLatin1(SUODATIN));
    if (polku.isEmpty())
        return;
    if (!polku.endsWith(QStringLiteral(".json"), Qt::CaseInsensitive))
        polku += QStringLiteral(".paja.json");
    kappale_.nimi = QFileInfo(polku).completeBaseName().remove(QStringLiteral(".paja"));
    if (!tallenna(polku))
        QMessageBox::warning(this, QStringLiteral("Save"), QStringLiteral("Could not write the file."));
}

bool Paaikkuna::varmistaTallennus()
{
    if (kappale_ == tallennettu_)
        return true;
    const auto vastaus = QMessageBox::question(this, QStringLiteral("Unsaved changes"),
        QStringLiteral("Save changes to %1?").arg(kappale_.nimi),
        QMessageBox::Save | QMessageBox::Discard | QMessageBox::Cancel);
    if (vastaus == QMessageBox::Cancel)
        return false;
    if (vastaus == QMessageBox::Save) {
        polku_.isEmpty() ? tallennaNimella() : void(tallenna(polku_));
        return kappale_ == tallennettu_;
    }
    return true;
}

void Paaikkuna::muokkaa(const std::function<void(Kappale &)> &muutos)
{
    Kappale ennen = kappale_;
    muutos(kappale_);
    if (kappale_ == ennen)
        return;
    kumottavat_.push_back(std::move(ennen));
    if (kumottavat_.size() > 200)
        kumottavat_.erase(kumottavat_.begin());
    uudelleen_.clear();
    paivitaKaikki();
}

void Paaikkuna::kumoa()
{
    if (kumottavat_.empty())
        return;
    uudelleen_.push_back(kappale_);
    kappale_ = kumottavat_.back();
    kumottavat_.pop_back();
    paivitaKaikki();
}

void Paaikkuna::teeUudelleen()
{
    if (uudelleen_.empty())
        return;
    kumottavat_.push_back(kappale_);
    kappale_ = uudelleen_.back();
    uudelleen_.pop_back();
    paivitaKaikki();
}

void Paaikkuna::paivitaKaikki()
{
    versio_ = std::clamp(versio_, 0, int(kappale_.versiot.size()) - 1);
    paivitetaan_ = true;
    tempo_->setValue(kappale_.tempo);
    tahdit_->setValue(kappale_.tahteja);
    const int perusIndeksi = perus_->findText(kappale_.perus);
    if (perusIndeksi >= 0)
        perus_->setCurrentIndex(perusIndeksi);
    asteikko_->setCurrentIndex(asteikkojenNimet().indexOf(asteikonNimi(kappale_.asteikko)));
    if (muistiinpanot_->toPlainText() != kappale_.versiot[versio_].muistiinpanot)
        muistiinpanot_->setPlainText(kappale_.versiot[versio_].muistiinpanot);
    muistiinpanoOtsikko_->setText(QStringLiteral("<b>Notes on version “%1”</b>").arg(kappale_.versiot[versio_].nimi.toHtmlEscaped()));
    paivitetaan_ = false;

    trackeri_->asetaAktiivinenVersio(versio_);
    trackeri_->paivita();
    rulla_->asetaVersio(versio_);
    rulla_->paivita();
    soitin_->asetaSisalto(kappale_, versio_);
    paivitaOtsikko();
    paivitaTila();
}

void Paaikkuna::paivitaOtsikko()
{
    setWindowTitle(QStringLiteral("%1%2 – Työpaja %3")
                       .arg(kappale_.nimi, kappale_ == tallennettu_ ? QString() : QStringLiteral(" *"),
                            QStringLiteral(TYOPAJA_VERSIO)));
}

void Paaikkuna::paivitaTila()
{
    // Tilarivi: mikä melodian sävel on kursorin kohdalla soivassa soinnussa.
    const int rivi = trackeri_->rivi();
    QString teksti;
    const MelodiaNuotti *nuotti = nullptr;
    const auto nuotit = kappale_.nuotit();
    for (const MelodiaNuotti &n : nuotit)
        if (n.alku <= rivi && rivi < n.alku + n.kesto)
            nuotti = &n;
    const auto jaksot = kappale_.jaksot(versio_);
    const SointuJakso *jakso = nullptr;
    for (const SointuJakso &j : jaksot)
        if (j.alku <= rivi && rivi < j.alku + j.kesto)
            jakso = &j;
    if (nuotti)
        teksti += QStringLiteral("Melody %1").arg(QString::fromStdString(nuotti->savel.nimi()));
    if (jakso) {
        const auto sointu = jasennaSointu(jakso->merkki);
        teksti += QStringLiteral("%1Chord %2").arg(teksti.isEmpty() ? QString() : QStringLiteral("   "), jakso->merkki);
        if (!sointu) {
            teksti += QStringLiteral("  (not a chord symbol this version knows)");
        } else {
            QStringList nimet;
            for (const auto &luokka : sointu->savelet)
                nimet << QString::fromStdString(luokka.nimi());
            teksti += QStringLiteral(" = %1").arg(nimet.join(QLatin1Char(' ')));
            if (nuotti)
                teksti += QStringLiteral("   →  the melody note is %1").arg(roolilause(rooli(*sointu, nuotti->savel)));
        }
    }
    statusBar()->showMessage(teksti);
}

void Paaikkuna::valitseVersio(int versio)
{
    if (versio < 0 || versio >= int(kappale_.versiot.size()) || versio == versio_)
        return;
    versio_ = versio;
    paivitaKaikki();
}

void Paaikkuna::soitaTaiPysayta()
{
    if (soitin_->soi()) {
        soitin_->pysayta();
        ajastin_->stop();
        trackeri_->asetaToistorivi(-1);
        rulla_->asetaToistorivi(-1);
        soita_->setText(QStringLiteral("▶ Play  (Space)"));
        return;
    }
    // Aloitetaan kursorin tahdin alusta: lähes aina se, mitä halutaan kuulla.
    soitin_->asetaSisalto(kappale_, versio_);
    soitin_->soita(trackeri_->rivi() / RIVIA_TAHDISSA * RIVIA_TAHDISSA);
    ajastin_->start();
    soita_->setText(QStringLiteral("■ Stop  (Space)"));
}

void Paaikkuna::uusiVersio(bool kopio)
{
    if (kappale_.versiot.size() >= 8) {
        statusBar()->showMessage(QStringLiteral("Eight versions is the limit for now."), 4000);
        return;
    }
    const QString nimi = QString(QChar(u'A' + int(kappale_.versiot.size())));
    const int lahde = kopio ? versio_ : -1;
    muokkaa([=](Kappale &k) { k.lisaaVersio(kopio ? k.versiot[lahde].nimi + QStringLiteral(" 2") : nimi, lahde); });
    valitseVersio(int(kappale_.versiot.size()) - 1);
    trackeri_->asetaKursori(trackeri_->rivi(), versio_ + 1);
}

void Paaikkuna::nimeaVersio()
{
    bool ok = false;
    const QString nimi = QInputDialog::getText(this, QStringLiteral("Rename version"), QStringLiteral("Name:"),
                                               QLineEdit::Normal, kappale_.versiot[versio_].nimi, &ok);
    if (ok && !nimi.trimmed().isEmpty()) {
        const int v = versio_;
        muokkaa([=](Kappale &k) { k.versiot[v].nimi = nimi.trimmed(); });
    }
}

void Paaikkuna::poistaVersio()
{
    if (kappale_.versiot.size() <= 1)
        return;
    const int v = versio_;
    muokkaa([=](Kappale &k) { k.versiot.erase(k.versiot.begin() + v); });
}

void Paaikkuna::kopioiTutorille()
{
    QApplication::clipboard()->setText(tutorteksti(kappale_));
    statusBar()->showMessage(QStringLiteral("Copied. Paste it into a chat with Claude or GPT."), 5000);
}

void Paaikkuna::keyPressEvent(QKeyEvent *e)
{
    // F1–F8: soiva versio, myös kesken toiston. Välilyönti: toisto.
    if (e->key() >= Qt::Key_F1 && e->key() <= Qt::Key_F8 && e->modifiers() == Qt::NoModifier) {
        valitseVersio(e->key() - Qt::Key_F1);
        return;
    }
    if (e->key() == Qt::Key_Space && !muistiinpanot_->hasFocus()) {
        soitaTaiPysayta();
        return;
    }
    QMainWindow::keyPressEvent(e);
}

void Paaikkuna::closeEvent(QCloseEvent *e)
{
    if (!varmistaTallennus()) {
        e->ignore();
        return;
    }
    soitin_->pysayta();
    QSettings().setValue(QStringLiteral("ikkuna"), saveGeometry());
    e->accept();
}

} // namespace paja
