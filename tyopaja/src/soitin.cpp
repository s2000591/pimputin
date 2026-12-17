#include "soitin.h"

#include <QAudioFormat>
#include <QAudioSink>
#include <QMediaDevices>

#include <cmath>
#include <vector>

namespace paja {

Aanilahde::Aanilahde(QObject *parent) : QIODevice(parent)
{
    open(QIODevice::ReadOnly);
}

void Aanilahde::asetaAanet(std::vector<Aani> aanet, long long silmukkaNaytteina)
{
    QMutexLocker l(&lukko_);
    aanet_ = std::move(aanet);
    silmukka_ = silmukkaNaytteina;
}

qint64 Aanilahde::bytesAvailable() const
{
    return 1 << 16;     // ääntä riittää aina: se lasketaan pyydettäessä
}

qint64 Aanilahde::readData(char *data, qint64 maxlen)
{
    const int n = int(maxlen / qint64(sizeof(qint16)));
    if (n <= 0)
        return 0;
    std::vector<float> puskuri(n);
    {
        QMutexLocker l(&lukko_);
        renderoi(aanet_, kohta_, n, puskuri.data(), silmukka_);
    }
    auto *ulos = reinterpret_cast<qint16 *>(data);
    for (int i = 0; i < n; ++i)
        ulos[i] = qint16(std::lround(puskuri[i] * 30000.0f));
    kohta_ += n;
    return qint64(n) * qint64(sizeof(qint16));
}

Soitin::Soitin(QObject *parent) : QObject(parent)
{
    const QAudioDevice laite = QMediaDevices::defaultAudioOutput();
    if (laite.isNull())
        return;                              // ei äänilaitetta (esim. testit): ohjelma toimii hiljaa
    QAudioFormat muoto;
    muoto.setSampleRate(NAYTETAAJUUS);
    muoto.setChannelCount(1);
    muoto.setSampleFormat(QAudioFormat::Int16);
    if (!laite.isFormatSupported(muoto))
        return;
    nielu_ = std::make_unique<QAudioSink>(laite, muoto);
    // Pieni puskuri, jotta version vaihto kuuluu heti (noin 60 ms).
    nielu_->setBufferSize(NAYTETAAJUUS * int(sizeof(qint16)) * 60 / 1000);
}

Soitin::~Soitin()
{
    if (nielu_)
        nielu_->stop();
}

void Soitin::asetaSisalto(const Kappale &kappale, int versio)
{
    tempo_ = kappale.tempo;
    silmukka_ = std::llround(kappale.rivit() * rivinKesto(kappale.tempo) * NAYTETAAJUUS);
    lahde_.asetaAanet(aanet(kappale, versio), silmukka_);
}

void Soitin::soita(int alkurivi)
{
    lahde_.asetaKohta(std::llround(alkurivi * rivinKesto(tempo_) * NAYTETAAJUUS));
    soi_ = true;
    if (nielu_) {
        nielu_->stop();
        nielu_->start(&lahde_);
    }
}

void Soitin::pysayta()
{
    soi_ = false;
    if (nielu_)
        nielu_->stop();
}

double Soitin::rivi() const
{
    if (silmukka_ <= 0)
        return 0.0;
    const long long nayte = lahde_.kohta() % silmukka_;
    return double(nayte) / NAYTETAAJUUS / rivinKesto(tempo_);
}

} // namespace paja
