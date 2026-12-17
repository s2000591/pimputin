#pragma once
// Toisto: syöttää syntetisaattorin laskemaa ääntä äänilaitteelle ja kertoo, missä kohdassa mennään.

#include "syntetisaattori.h"

#include <QIODevice>
#include <QMutex>
#include <QObject>

#include <atomic>
#include <memory>

class QAudioSink;

namespace paja {

// Äänilaite hakee näytteitä tästä (pull-tila). Äänilista voidaan vaihtaa kesken toiston.
class Aanilahde : public QIODevice
{
    Q_OBJECT
public:
    explicit Aanilahde(QObject *parent = nullptr);
    void asetaAanet(std::vector<Aani> aanet, long long silmukkaNaytteina);
    void asetaKohta(long long nayte) { kohta_ = nayte; }
    long long kohta() const { return kohta_; }
    bool isSequential() const override { return true; }
    qint64 bytesAvailable() const override;

protected:
    qint64 readData(char *data, qint64 maxlen) override;
    qint64 writeData(const char *, qint64) override { return 0; }

private:
    QMutex lukko_;
    std::vector<Aani> aanet_;
    long long silmukka_ = 0;
    std::atomic<long long> kohta_{0};
};

class Soitin : public QObject
{
    Q_OBJECT
public:
    explicit Soitin(QObject *parent = nullptr);
    ~Soitin() override;
    // Päivittää soitettavan sisällön (kappale muuttui tai versio vaihtui). Toisto jatkuu.
    void asetaSisalto(const Kappale &kappale, int versio);
    void soita(int alkurivi);
    void pysayta();
    bool soi() const { return soi_; }
    // Toistokohta rivinä (kuudestoistaosina), silmukan sisällä.
    double rivi() const;
    // Onko koneessa äänilaite. Ilman sitä ohjelma toimii muuten, mutta ei soi.
    bool aaniKaytossa() const { return bool(nielu_); }

private:
    Aanilahde lahde_;
    std::unique_ptr<QAudioSink> nielu_;
    bool soi_ = false;
    int tempo_ = 90;
    long long silmukka_ = 0;
};

} // namespace paja
