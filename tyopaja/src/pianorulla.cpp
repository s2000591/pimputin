#include "pianorulla.h"

#include "sointumerkki.h"

#include <QMouseEvent>
#include <QPainter>

namespace paja {

namespace {
const int REUNA = 44;      // vasemman reunan sävelnimet
const QColor TAUSTA(250, 249, 245), MUSTA_RIVI(240, 238, 231), VIIVA(222, 219, 210), TAHTIVIIVA(170, 168, 160);
const QColor MELODIA(35, 105, 220), SOINTU(120, 170, 130), BASSO(90, 135, 100), TOISTO(230, 150, 30), TEKSTI(120, 120, 130);
}

Pianorulla::Pianorulla(QWidget *parent) : QWidget(parent)
{
    setMinimumHeight(180);
}

void Pianorulla::asetaKappale(const Kappale *kappale)
{
    kappale_ = kappale;
    update();
}

void Pianorulla::asetaVersio(int versio)
{
    versio_ = versio;
    update();
}

void Pianorulla::asetaToistorivi(double rivi)
{
    toistorivi_ = rivi;
    update();
}

void Pianorulla::asetaKursoririvi(int rivi)
{
    kursori_ = rivi;
    update();
}

void Pianorulla::paintEvent(QPaintEvent *)
{
    QPainter p(this);
    p.fillRect(rect(), TAUSTA);
    if (!kappale_)
        return;
    // Näytettävä ääniala sisällön mukaan, vähintään kaksi oktaavia.
    struct Palkki { int midi, alku, kesto; QColor vari; };
    std::vector<Palkki> palkit;
    for (const SointuJakso &j : kappale_->jaksot(versio_)) {
        const auto sointu = jasennaSointu(j.merkki);
        if (!sointu)
            continue;
        const std::vector<int> savelet = asettele(*sointu);
        for (std::size_t i = 0; i < savelet.size(); ++i)
            palkit.push_back({savelet[i], j.alku, j.kesto, i == 0 ? BASSO : SOINTU});
    }
    for (const MelodiaNuotti &n : kappale_->nuotit())
        palkit.push_back({n.savel.midi(), n.alku, n.kesto, MELODIA});
    int alin = 48, ylin = 72;
    for (const Palkki &b : palkit) {
        alin = std::min(alin, b.midi - 2);
        ylin = std::max(ylin, b.midi + 2);
    }
    const double rivinKorkeus = double(height()) / (ylin - alin + 1);
    const double rivinLeveys = double(width() - REUNA) / kappale_->rivit();
    auto y = [&](int midi) { return (ylin - midi) * rivinKorkeus; };
    auto x = [&](double rivi) { return REUNA + rivi * rivinLeveys; };

    for (int midi = alin; midi <= ylin; ++midi) {
        const int luokka = midi % 12;
        const bool musta = luokka == 1 || luokka == 3 || luokka == 6 || luokka == 8 || luokka == 10;
        if (musta)
            p.fillRect(QRectF(REUNA, y(midi), width() - REUNA, rivinKorkeus), MUSTA_RIVI);
        if (luokka == 0) {
            p.setPen(TEKSTI);
            p.drawText(QRectF(0, y(midi) - 4, REUNA - 6, rivinKorkeus + 8), Qt::AlignRight | Qt::AlignVCenter,
                       QStringLiteral("C%1").arg(midi / 12 - 1));
            p.setPen(VIIVA);
            p.drawLine(QPointF(REUNA, y(midi) + rivinKorkeus), QPointF(width(), y(midi) + rivinKorkeus));
        }
    }
    for (int r = 0; r <= kappale_->rivit(); r += RIVIA_ISKUSSA) {
        p.setPen(r % RIVIA_TAHDISSA == 0 ? TAHTIVIIVA : VIIVA);
        p.drawLine(QPointF(x(r), 0), QPointF(x(r), height()));
    }
    p.setPen(Qt::NoPen);
    for (const Palkki &b : palkit) {
        p.setBrush(b.vari);
        p.drawRoundedRect(QRectF(x(b.alku) + 1, y(b.midi) + 1, b.kesto * rivinLeveys - 2,
                                 std::max(3.0, rivinKorkeus - 2)), 2, 2);
    }
    p.setPen(QPen(TEKSTI, 1, Qt::DashLine));
    p.drawLine(QPointF(x(kursori_), 0), QPointF(x(kursori_), height()));
    if (toistorivi_ >= 0) {
        p.setPen(QPen(TOISTO, 2));
        p.drawLine(QPointF(x(toistorivi_), 0), QPointF(x(toistorivi_), height()));
    }
}

void Pianorulla::mousePressEvent(QMouseEvent *e)
{
    if (!kappale_ || e->position().x() < REUNA)
        return;
    const double rivinLeveys = double(width() - REUNA) / kappale_->rivit();
    emit riviValittu(std::clamp(int((e->position().x() - REUNA) / rivinLeveys), 0, kappale_->rivit() - 1));
}

} // namespace paja
