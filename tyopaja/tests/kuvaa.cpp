// Kehitystyökalu: pääikkuna kuvaksi ilman näyttöä.   paja_kuvaa <kohde.png> [versio] [rivi] [sarake]
#include "paaikkuna.h"
#include "trackeri.h"

#include <QApplication>
#include <QStyleFactory>

int main(int argc, char *argv[])
{
    QApplication app(argc, argv);
    QApplication::setOrganizationName(QStringLiteral("Tyopaja-kuvaus"));   // ei sotke oikeita asetuksia
    QApplication::setApplicationName(QStringLiteral("Tyopaja"));
    QApplication::setStyle(QStyleFactory::create(QStringLiteral("Fusion")));
    paja::Paaikkuna w;
    w.asetaKappale(paja::esimerkki());
    w.resize(1280, 760);
    w.show();
    w.valitseVersio(argc > 2 ? QString(argv[2]).toInt() : 1);
    w.trackeri()->asetaKursori(argc > 3 ? QString(argv[3]).toInt() : 40, argc > 4 ? QString(argv[4]).toInt() : 2);
    QApplication::processEvents();
    return w.grab().save(QString::fromLocal8Bit(argc > 1 ? argv[1] : "tyopaja.png")) ? 0 : 1;
}
