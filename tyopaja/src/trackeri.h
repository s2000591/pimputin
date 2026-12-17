#pragma once
// Tracker-näkymä: rivit ovat kuudestoistaosia, sarakkeina melodia ja soinnutusversiot.
//
// Melodiasarakkeeseen kirjoitetaan nuotteja tietokoneen näppäimistöllä kuten trackereissa
// (Z S X D C ... = alempi oktaavi, Q 2 W 3 E ... = ylempi). Sointusarakkeeseen kirjoitetaan
// sointumerkki tekstinä. Näkymä ei omista kappaletta: muutokset tehdään pääikkunan kautta,
// jotta kumoaminen ja toisto pysyvät ajan tasalla.

#include "kappale.h"

#include <QAbstractScrollArea>

#include <functional>

class QLineEdit;

namespace paja {

class Trackeri : public QAbstractScrollArea
{
    Q_OBJECT
public:
    explicit Trackeri(QWidget *parent = nullptr);

    void asetaKappale(const Kappale *kappale);
    // Kaikki muutokset kulkevat tämän kautta (pääikkuna tallentaa kumoamistilan ja päivittää toiston).
    std::function<void(const std::function<void(Kappale &)> &)> muokkaa;

    int rivi() const { return rivi_; }
    int sarake() const { return sarake_; }          // 0 = melodia, 1.. = versiot
    void asetaKursori(int rivi, int sarake);
    void asetaAktiivinenVersio(int versio);
    void asetaToistorivi(double rivi);              // negatiivinen = ei toistoa
    int oktaavi() const { return oktaavi_; }
    void asetaOktaavi(int oktaavi);
    void asetaAskel(int askel) { askel_ = askel; }
    void paivita();                                 // kappale muuttui

signals:
    void kursoriMuuttui();
    void versioValittu(int versio);                 // klikattu version otsikkoa tai saraketta
    void oktaaviMuuttui(int oktaavi);
    void nuottiSoitettu(int midi);                  // esikuuntelu nuottia kirjoitettaessa

protected:
    void paintEvent(QPaintEvent *) override;
    void resizeEvent(QResizeEvent *) override;
    void keyPressEvent(QKeyEvent *) override;
    void mousePressEvent(QMouseEvent *) override;
    void mouseDoubleClickEvent(QMouseEvent *) override;
    bool eventFilter(QObject *, QEvent *) override;

private:
    QRect solunAlue(int rivi, int sarake) const;
    int sarakkeenX(int sarake) const;
    void nakyviin();
    void aloitaMuokkaus(const QString &alkuteksti, bool korvaa);
    void lopetaMuokkaus(bool hyvaksy);
    void siirry(int rivit, int sarakkeet);
    void paivitaVieritys();

    const Kappale *kappale_ = nullptr;
    int rivi_ = 0;
    int sarake_ = 0;
    int aktiivinen_ = 0;
    double toistorivi_ = -1;
    int oktaavi_ = 4;
    int askel_ = 2;
    QLineEdit *muokkain_ = nullptr;
};

// Näppäin -> puolisävelet oktaavin C:stä (alarivi 0–12, ylärivi 12–28), tai -1.
int nuottinappain(int qtNappain);

} // namespace paja
