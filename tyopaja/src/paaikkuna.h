#pragma once
// Työpajan pääikkuna: tracker vasemmalla, piano roll ja muistiinpanot oikealla, toisto ylhäällä.

#include "kappale.h"

#include <QMainWindow>

#include <functional>
#include <vector>

class QComboBox;
class QLabel;
class QPlainTextEdit;
class QSpinBox;
class QTimer;

namespace paja {

class Pianorulla;
class Soitin;
class Trackeri;

class Paaikkuna : public QMainWindow
{
    Q_OBJECT
public:
    explicit Paaikkuna(QWidget *parent = nullptr);
    ~Paaikkuna() override;

    const Kappale &kappale() const { return kappale_; }
    void asetaKappale(const Kappale &kappale, const QString &polku = QString());
    bool avaa(const QString &polku);
    bool tallenna(const QString &polku);
    void valitseVersio(int versio);
    int versio() const { return versio_; }
    Trackeri *trackeri() const { return trackeri_; }

protected:
    void closeEvent(QCloseEvent *) override;
    void keyPressEvent(QKeyEvent *) override;

private:
    void rakennaValikot();
    void rakennaTyokalurivi();
    // Kaikki mallin muutokset kulkevat tästä: kumoamistila talteen, näkymät ja toisto ajan tasalle.
    void muokkaa(const std::function<void(Kappale &)> &muutos);
    void paivitaKaikki();
    void paivitaTila();
    void paivitaOtsikko();
    void kumoa();
    void teeUudelleen();
    void soitaTaiPysayta();
    void uusiVersio(bool kopio);
    void nimeaVersio();
    void poistaVersio();
    void kopioiTutorille();
    bool varmistaTallennus();
    void tallennaNimella();

    Kappale kappale_;
    Kappale tallennettu_;                  // viimeksi tallennettu tila (muutosten tunnistamiseen)
    QString polku_;
    std::vector<Kappale> kumottavat_;
    std::vector<Kappale> uudelleen_;
    int versio_ = 0;                       // soiva ja muistiinpanoissa näkyvä versio

    Trackeri *trackeri_ = nullptr;
    Pianorulla *rulla_ = nullptr;
    QPlainTextEdit *muistiinpanot_ = nullptr;
    QLabel *muistiinpanoOtsikko_ = nullptr;
    QSpinBox *tempo_ = nullptr;
    QSpinBox *tahdit_ = nullptr;
    QSpinBox *askel_ = nullptr;
    QComboBox *perus_ = nullptr;
    QComboBox *asteikko_ = nullptr;
    QLabel *oktaavi_ = nullptr;
    QAction *soita_ = nullptr;
    Soitin *soitin_ = nullptr;
    QTimer *ajastin_ = nullptr;
    bool paivitetaan_ = false;             // estää säätimien signaalit, kun arvot asetetaan mallista
};

} // namespace paja
