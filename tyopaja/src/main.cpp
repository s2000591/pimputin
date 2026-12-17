#include "paaikkuna.h"

#include <QApplication>
#include <QStyleFactory>

int main(int argc, char *argv[])
{
    QApplication app(argc, argv);
    QApplication::setOrganizationName(QStringLiteral("Attic Workshop"));
    QApplication::setApplicationName(QStringLiteral("Tyopaja"));
    QApplication::setStyle(QStyleFactory::create(QStringLiteral("Fusion")));
    paja::Paaikkuna ikkuna;
    if (argc > 1)
        ikkuna.avaa(QString::fromLocal8Bit(argv[1]));
    ikkuna.show();
    return app.exec();
}
