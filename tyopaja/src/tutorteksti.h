#pragma once
// Kappale tekstiksi, jonka voi liittää tekoälylle (Claude tai GPT) keskusteluun.
//
// Tämä on silta ennen varsinaista tutoria: ilman API-avainta, mutta niin, että malli saa
// melodian, kaikki soinnutusversiot, melodian sävelen roolin jokaisessa soinnussa ja omat
// muistiinpanot samassa muodossa.

#include "kappale.h"

namespace paja {

QString tutorteksti(const Kappale &kappale);

} // namespace paja
