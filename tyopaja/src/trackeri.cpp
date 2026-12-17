#include "trackeri.h"

#include "sointumerkki.h"

#include <QKeyEvent>
#include <QLineEdit>
#include <QPainter>
#include <QScrollBar>

namespace paja {

namespace {
const int RIVIKORKEUS = 22;
const int OTSIKKO = 30;
const int NUMEROLEVEYS = 52;
const int MELODIALEVEYS = 84;
const int SOINTULEVEYS = 128;

const QColor TAUSTA(250, 249, 245), TAHTI(232, 229, 220), ISKU(241, 239, 232), VIIVA(214, 211, 202);
const QColor TEKSTI(40, 40, 48), HIMMEA(150, 150, 160), KOROSTUS(35, 105, 220), VIRHE(200, 55, 55);
const QColor AKTIIVINEN(226, 236, 252), TOISTO(255, 236, 170);
}

int nuottinappain(int k)
{
    static const int alarivi[] = {Qt::Key_Z, Qt::Key_S, Qt::Key_X, Qt::Key_D, Qt::Key_C, Qt::Key_V, Qt::Key_G,
                                  Qt::Key_B, Qt::Key_H, Qt::Key_N, Qt::Key_J, Qt::Key_M, Qt::Key_Comma};
    static const int ylarivi[] = {Qt::Key_Q, Qt::Key_2, Qt::Key_W, Qt::Key_3, Qt::Key_E, Qt::Key_R, Qt::Key_5,
                                  Qt::Key_T, Qt::Key_6, Qt::Key_Y, Qt::Key_7, Qt::Key_U, Qt::Key_I, Qt::Key_9,
                                  Qt::Key_O, Qt::Key_0, Qt::Key_P};
    for (int i = 0; i < 13; ++i)
        if (alarivi[i] == k)
            return i;
    for (int i = 0; i < 17; ++i)
        if (ylarivi[i] == k)
            return 12 + i;
    return -1;
}

Trackeri::Trackeri(QWidget *parent) : QAbstractScrollArea(parent)
{
    setFocusPolicy(Qt::StrongFocus);
    QFont f(QStringLiteral("Consolas"));
    f.setStyleHint(QFont::Monospace);
    f.setPointSize(11);
    setFont(f);
    verticalScrollBar()->setSingleStep(RIVIKORKEUS);
    horizontalScrollBar()->setSingleStep(40);
    muokkain_ = new QLineEdit(viewport());
    muokkain_->hide();
    muokkain_->setFrame(false);
    connect(muokkain_, &QLineEdit::returnPressed, this, [this] { lopetaMuokkaus(true); });
    muokkain_->installEventFilter(this);
}

void Trackeri::asetaKappale(const Kappale *kappale)
{
    kappale_ = kappale;
    paivita();
}

void Trackeri::paivita()
{
    if (!kappale_)
        return;
    rivi_ = std::clamp(rivi_, 0, kappale_->rivit() - 1);
    sarake_ = std::clamp(sarake_, 0, int(kappale_->versiot.size()));
    paivitaVieritys();
    viewport()->update();
}

void Trackeri::paivitaVieritys()
{
    if (!kappale_)
        return;
    const int korkeus = kappale_->rivit() * RIVIKORKEUS + OTSIKKO;
    const int leveys = NUMEROLEVEYS + MELODIALEVEYS + int(kappale_->versiot.size()) * SOINTULEVEYS;
    verticalScrollBar()->setRange(0, std::max(0, korkeus - viewport()->height()));
    verticalScrollBar()->setPageStep(viewport()->height());
    horizontalScrollBar()->setRange(0, std::max(0, leveys - viewport()->width()));
    horizontalScrollBar()->setPageStep(viewport()->width());
}

void Trackeri::resizeEvent(QResizeEvent *)
{
    paivitaVieritys();
}

int Trackeri::sarakkeenX(int sarake) const
{
    const int x = sarake == 0 ? NUMEROLEVEYS : NUMEROLEVEYS + MELODIALEVEYS + (sarake - 1) * SOINTULEVEYS;
    return x - horizontalScrollBar()->value();
}

QRect Trackeri::solunAlue(int rivi, int sarake) const
{
    const int y = OTSIKKO + rivi * RIVIKORKEUS - verticalScrollBar()->value();
    return QRect(sarakkeenX(sarake), y, sarake == 0 ? MELODIALEVEYS : SOINTULEVEYS, RIVIKORKEUS);
}

void Trackeri::asetaKursori(int rivi, int sarake)
{
    if (!kappale_)
        return;
    lopetaMuokkaus(true);
    rivi_ = std::clamp(rivi, 0, kappale_->rivit() - 1);
    sarake_ = std::clamp(sarake, 0, int(kappale_->versiot.size()));
    nakyviin();
    viewport()->update();
    emit kursoriMuuttui();
}

void Trackeri::asetaAktiivinenVersio(int versio)
{
    aktiivinen_ = versio;
    viewport()->update();
}

void Trackeri::asetaToistorivi(double rivi)
{
    if (int(toistorivi_) == int(rivi) && (toistorivi_ < 0) == (rivi < 0))
        return;
    toistorivi_ = rivi;
    viewport()->update();
}

void Trackeri::asetaOktaavi(int oktaavi)
{
    oktaavi_ = std::clamp(oktaavi, 1, 7);
    emit oktaaviMuuttui(oktaavi_);
}

void Trackeri::nakyviin()
{
    const int y = rivi_ * RIVIKORKEUS;
    QScrollBar *v = verticalScrollBar();
    const int nakyva = viewport()->height() - OTSIKKO;
    if (y < v->value())
        v->setValue(y);
    else if (y + RIVIKORKEUS > v->value() + nakyva)
        v->setValue(y + RIVIKORKEUS - nakyva);
    QScrollBar *h = horizontalScrollBar();
    const QRect alue = solunAlue(rivi_, sarake_);
    if (alue.right() > viewport()->width())
        h->setValue(h->value() + alue.right() - viewport()->width());
    else if (alue.left() < NUMEROLEVEYS && sarake_ > 0)
        h->setValue(h->value() - (NUMEROLEVEYS - alue.left()));
    else if (sarake_ == 0)
        h->setValue(0);
}

void Trackeri::paintEvent(QPaintEvent *)
{
    QPainter p(viewport());
    p.fillRect(viewport()->rect(), TAUSTA);
    if (!kappale_)
        return;
    const int versioita = int(kappale_->versiot.size());
    const int eka = verticalScrollBar()->value() / RIVIKORKEUS;
    const int viimeinen = std::min(kappale_->rivit() - 1, eka + viewport()->height() / RIVIKORKEUS + 1);
    const int kokoLeveys = sarakkeenX(versioita) + (versioita ? SOINTULEVEYS : MELODIALEVEYS);

    // Aktiivisen (soivan) version sarake taustavärillä koko korkeudelta.
    if (aktiivinen_ >= 0 && aktiivinen_ < versioita)
        p.fillRect(QRect(sarakkeenX(aktiivinen_ + 1), 0, SOINTULEVEYS, viewport()->height()), AKTIIVINEN);

    for (int r = eka; r <= viimeinen; ++r) {
        const int y = OTSIKKO + r * RIVIKORKEUS - verticalScrollBar()->value();
        const QRect rivinAlue(0, y, kokoLeveys, RIVIKORKEUS);
        if (toistorivi_ >= 0 && int(toistorivi_) == r)
            p.fillRect(rivinAlue, TOISTO);
        else if (r % RIVIA_TAHDISSA == 0)
            p.fillRect(QRect(0, y, NUMEROLEVEYS + MELODIALEVEYS, RIVIKORKEUS), TAHTI);
        else if (r % RIVIA_ISKUSSA == 0)
            p.fillRect(QRect(0, y, NUMEROLEVEYS + MELODIALEVEYS, RIVIKORKEUS), ISKU);

        // Rivinumero muodossa tahti.isku iskujen kohdalla.
        p.setPen(r % RIVIA_ISKUSSA == 0 ? TEKSTI : HIMMEA);
        const QString numero = r % RIVIA_ISKUSSA == 0
            ? QStringLiteral("%1.%2").arg(r / RIVIA_TAHDISSA + 1).arg((r % RIVIA_TAHDISSA) / RIVIA_ISKUSSA + 1)
            : QStringLiteral("·");
        p.drawText(QRect(4 - horizontalScrollBar()->value(), y, NUMEROLEVEYS - 8, RIVIKORKEUS),
                   Qt::AlignVCenter | Qt::AlignRight, numero);

        // Melodia
        const Solu &solu = kappale_->melodia[r];
        QString teksti = QStringLiteral("---");
        p.setPen(HIMMEA);
        if (solu.tyyppi == Solu::Tyyppi::Nuotti) {
            teksti = QString::fromStdString(solu.savel->nimi());
            p.setPen(TEKSTI);
        } else if (solu.tyyppi == Solu::Tyyppi::Katko) {
            teksti = QStringLiteral("===");
        }
        p.drawText(solunAlue(r, 0).adjusted(10, 0, 0, 0), Qt::AlignVCenter | Qt::AlignLeft, teksti);

        // Soinnut
        for (int v = 0; v < versioita; ++v) {
            const QString &merkki = kappale_->versiot[v].soinnut[r];
            if (merkki.isEmpty())
                continue;
            const bool kelpaa = merkki == SOINTUKATKO || jasennaSointu(merkki).has_value();
            p.setPen(kelpaa ? TEKSTI : VIRHE);
            p.drawText(solunAlue(r, v + 1).adjusted(10, 0, -4, 0), Qt::AlignVCenter | Qt::AlignLeft, merkki);
        }
    }

    // Kursori
    if (!muokkain_->isVisible()) {
        p.setPen(QPen(hasFocus() ? KOROSTUS : HIMMEA, 2));
        p.setBrush(Qt::NoBrush);
        p.drawRect(solunAlue(rivi_, sarake_).adjusted(1, 1, -2, -2));
    }

    // Otsikkorivi pysyy paikallaan vieritettäessä.
    p.fillRect(QRect(0, 0, viewport()->width(), OTSIKKO), TAHTI);
    p.setPen(TEKSTI);
    QFont lihava = font();
    lihava.setBold(true);
    p.setFont(lihava);
    p.drawText(QRect(sarakkeenX(0), 0, MELODIALEVEYS, OTSIKKO).adjusted(10, 0, 0, 0), Qt::AlignVCenter, QStringLiteral("Melody"));
    for (int v = 0; v < versioita; ++v) {
        const QRect alue(sarakkeenX(v + 1), 0, SOINTULEVEYS, OTSIKKO);
        if (v == aktiivinen_)
            p.fillRect(alue, KOROSTUS);
        p.setPen(v == aktiivinen_ ? Qt::white : TEKSTI);
        const QString otsikko = QStringLiteral("F%1 %2").arg(v + 1).arg(kappale_->versiot[v].nimi);
        p.drawText(alue.adjusted(10, 0, -4, 0), Qt::AlignVCenter,
                   p.fontMetrics().elidedText(otsikko, Qt::ElideRight, SOINTULEVEYS - 14));
    }
    p.setPen(VIIVA);
    p.drawLine(0, OTSIKKO, viewport()->width(), OTSIKKO);
    for (int s = 0; s <= versioita + 1; ++s) {
        const int x = s <= versioita ? sarakkeenX(s) : kokoLeveys;
        p.drawLine(x, 0, x, viewport()->height());
    }
}

void Trackeri::siirry(int rivit, int sarakkeet)
{
    asetaKursori(rivi_ + rivit, sarake_ + sarakkeet);
}

void Trackeri::aloitaMuokkaus(const QString &alkuteksti, bool korvaa)
{
    if (!kappale_ || sarake_ == 0)
        return;
    const QString nykyinen = kappale_->versiot[sarake_ - 1].soinnut[rivi_];
    muokkain_->setGeometry(solunAlue(rivi_, sarake_).adjusted(6, 1, -2, -1));
    muokkain_->setText(korvaa ? alkuteksti : nykyinen);
    muokkain_->show();
    muokkain_->setFocus();
    if (!korvaa)
        muokkain_->selectAll();
    viewport()->update();
}

void Trackeri::lopetaMuokkaus(bool hyvaksy)
{
    if (!muokkain_->isVisible())
        return;
    QString teksti = muokkain_->text().trimmed();
    // "dm7" tarkoittaa lähes varmasti Dm7:ää: pohjasävelen kirjain isoksi.
    if (!teksti.isEmpty() && teksti[0] >= QLatin1Char('a') && teksti[0] <= QLatin1Char('g'))
        teksti[0] = teksti[0].toUpper();
    muokkain_->hide();
    setFocus();
    if (hyvaksy && muokkaa && kappale_ && sarake_ > 0 && teksti != kappale_->versiot[sarake_ - 1].soinnut[rivi_]) {
        const int versio = sarake_ - 1, rivi = rivi_;
        muokkaa([=](Kappale &k) { k.asetaSointu(versio, rivi, teksti); });
    }
    viewport()->update();
}

bool Trackeri::eventFilter(QObject *kohde, QEvent *e)
{
    // Sointumerkin kirjoitus: Esc peruu, muualle klikkaaminen hyväksyy.
    if (kohde == muokkain_ && muokkain_->isVisible()) {
        if (e->type() == QEvent::KeyPress && static_cast<QKeyEvent *>(e)->key() == Qt::Key_Escape) {
            lopetaMuokkaus(false);
            return true;
        }
        if (e->type() == QEvent::FocusOut) {
            lopetaMuokkaus(true);
            return false;
        }
    }
    return QAbstractScrollArea::eventFilter(kohde, e);
}

void Trackeri::keyPressEvent(QKeyEvent *e)
{
    if (!kappale_)
        return;
    const int k = e->key();
    const bool ohjaus = e->modifiers() & (Qt::ControlModifier | Qt::AltModifier | Qt::MetaModifier);
    if (ohjaus) {
        QAbstractScrollArea::keyPressEvent(e);      // pikanäppäimet pääikkunalle
        return;
    }
    switch (k) {
    case Qt::Key_Up: siirry(-1, 0); return;
    case Qt::Key_Down: siirry(1, 0); return;
    case Qt::Key_Left: siirry(0, -1); return;
    case Qt::Key_Right: siirry(0, 1); return;
    case Qt::Key_Tab: siirry(0, 1); return;
    case Qt::Key_Backtab: siirry(0, -1); return;
    case Qt::Key_PageUp: siirry(-RIVIA_TAHDISSA, 0); return;
    case Qt::Key_PageDown: siirry(RIVIA_TAHDISSA, 0); return;
    case Qt::Key_Home: asetaKursori(0, sarake_); return;
    case Qt::Key_End: asetaKursori(kappale_->rivit() - 1, sarake_); return;
    case Qt::Key_Slash: asetaOktaavi(oktaavi_ - 1); return;
    case Qt::Key_Asterisk: asetaOktaavi(oktaavi_ + 1); return;
    case Qt::Key_Delete:
    case Qt::Key_Backspace:
        if (muokkaa) {
            const int rivi = rivi_, sarake = sarake_;
            muokkaa([=](Kappale &kp) { sarake == 0 ? kp.tyhjenna(rivi) : kp.asetaSointu(sarake - 1, rivi, QString()); });
            siirry(k == Qt::Key_Backspace ? -askel_ : askel_, 0);
        }
        return;
    default: break;
    }
    if (sarake_ == 0) {
        // Melodia: nuottinäppäimet, 1 tai A = katko.
        if (k == Qt::Key_1 || k == Qt::Key_A) {
            if (muokkaa) {
                const int rivi = rivi_;
                muokkaa([=](Kappale &kp) { kp.asetaKatko(rivi); });
                siirry(askel_, 0);
            }
            return;
        }
        const int n = nuottinappain(k);
        if (n >= 0 && muokkaa) {
            const int midi = (oktaavi_ + 1) * 12 + n;      // alarivin Z = valitun oktaavin C
            const auto savel = kirjoita(midi, kappale_->savellaji());
            if (savel) {
                const int rivi = rivi_;
                const harmonia::Savel s = *savel;
                muokkaa([=](Kappale &kp) { kp.asetaNuotti(rivi, s); });
                emit nuottiSoitettu(midi);
                siirry(askel_, 0);
            }
            return;
        }
    } else {
        // Sointusarake: Enter muokkaa, kirjoittaminen aloittaa uuden merkin.
        if (k == Qt::Key_Return || k == Qt::Key_Enter) {
            aloitaMuokkaus(QString(), false);
            return;
        }
        const QString teksti = e->text();
        if (!teksti.isEmpty() && teksti[0].isPrint() && !teksti[0].isSpace()) {
            aloitaMuokkaus(teksti, true);
            return;
        }
    }
    QAbstractScrollArea::keyPressEvent(e);
}

void Trackeri::mousePressEvent(QMouseEvent *e)
{
    if (!kappale_)
        return;
    setFocus();
    const int x = e->position().toPoint().x() + horizontalScrollBar()->value();
    int sarake = 0;
    if (x >= NUMEROLEVEYS + MELODIALEVEYS)
        sarake = 1 + (x - NUMEROLEVEYS - MELODIALEVEYS) / SOINTULEVEYS;
    sarake = std::min(sarake, int(kappale_->versiot.size()));
    if (e->position().toPoint().y() < OTSIKKO) {
        if (sarake > 0)
            emit versioValittu(sarake - 1);
        return;
    }
    const int rivi = (e->position().toPoint().y() - OTSIKKO + verticalScrollBar()->value()) / RIVIKORKEUS;
    asetaKursori(rivi, sarake);
    if (sarake > 0)
        emit versioValittu(sarake - 1);
}

void Trackeri::mouseDoubleClickEvent(QMouseEvent *e)
{
    mousePressEvent(e);
    if (sarake_ > 0 && e->position().toPoint().y() >= OTSIKKO)
        aloitaMuokkaus(QString(), false);
}

} // namespace paja
