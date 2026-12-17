#pragma once
// Piano roll: melodia ja soivan version soinnut aikajanalla. Versiossa 0.1 vain katseltava;
// klikkaus siirtää trackerin kursorin samaan kohtaan.

#include "kappale.h"

#include <QWidget>

namespace paja {

class Pianorulla : public QWidget
{
    Q_OBJECT
public:
    explicit Pianorulla(QWidget *parent = nullptr);
    void asetaKappale(const Kappale *kappale);
    void asetaVersio(int versio);
    void asetaToistorivi(double rivi);
    void asetaKursoririvi(int rivi);
    void paivita() { update(); }

signals:
    void riviValittu(int rivi);

protected:
    void paintEvent(QPaintEvent *) override;
    void mousePressEvent(QMouseEvent *) override;

private:
    const Kappale *kappale_ = nullptr;
    int versio_ = 0;
    double toistorivi_ = -1;
    int kursori_ = 0;
};

} // namespace paja
