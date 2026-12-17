#include "tutorteksti.h"

#include "sointumerkki.h"

#include <QStringList>

namespace paja {

namespace {
// Rivi muodossa tahti.isku (ja kuudestoistaosa, jos ei iskulla): rivi 20 -> "2.2".
QString paikka(int rivi)
{
    const int tahti = rivi / RIVIA_TAHDISSA + 1;
    const int isku = (rivi % RIVIA_TAHDISSA) / RIVIA_ISKUSSA + 1;
    const int osa = rivi % RIVIA_ISKUSSA;
    return osa == 0 ? QStringLiteral("%1.%2").arg(tahti).arg(isku)
                    : QStringLiteral("%1.%2+%3/4").arg(tahti).arg(isku).arg(osa);
}
}

QString tutorteksti(const Kappale &k)
{
    QStringList rivit;
    rivit << QStringLiteral("I am studying harmonisation with my own melody. Below is the melody and "
                            "my harmonisations of it. Please compare the versions: what each chord does "
                            "to the melody note above it, where the versions differ and what that changes "
                            "in the direction and tension of the phrase. Act as a teacher, not a composer: "
                            "do not write chords, melodies or progressions for me and do not offer "
                            "alternatives unless I ask for them. If something is worth exploring, ask me "
                            "a question or give a hint instead. I decide what a chord feels like to me; "
                            "describe mechanisms rather than fixed emotions. Positions are bar.beat in 4/4.")
          << QString()
          << QStringLiteral("Piece: %1").arg(k.nimi)
          << QStringLiteral("Key: %1 %2   Tempo: %3 BPM   Bars: %4")
                 .arg(k.perus, asteikonNayttonimi(k.asteikko)).arg(k.tempo).arg(k.tahteja)
          << QString()
          << QStringLiteral("Melody (position: note, length in quarter notes):");
    const auto nuotit = k.nuotit();
    for (const MelodiaNuotti &n : nuotit)
        rivit << QStringLiteral("  %1: %2, %3").arg(paikka(n.alku), QString::fromStdString(n.savel.nimi()), murtona(n.kesto));

    for (int v = 0; v < int(k.versiot.size()); ++v) {
        rivit << QString() << QStringLiteral("Version \"%1\":").arg(k.versiot[v].nimi);
        for (const SointuJakso &j : k.jaksot(v)) {
            const auto sointu = jasennaSointu(j.merkki);
            // Melodian sävelet tämän soinnun aikana ja niiden roolit soinnussa.
            QStringList roolit;
            for (const MelodiaNuotti &n : nuotit) {
                if (n.alku + n.kesto <= j.alku || n.alku >= j.alku + j.kesto)
                    continue;
                const QString nimi = QString::fromStdString(n.savel.nimi());
                roolit << (sointu ? QStringLiteral("%1 = %2").arg(nimi, rooli(*sointu, n.savel)) : nimi);
            }
            rivit << QStringLiteral("  %1: %2 (%3 quarters)%4")
                         .arg(paikka(j.alku), j.merkki, murtona(j.kesto),
                              roolit.isEmpty() ? QString() : QStringLiteral("   melody: ") + roolit.join(QStringLiteral(", ")));
        }
        if (!k.versiot[v].muistiinpanot.trimmed().isEmpty())
            rivit << QStringLiteral("  My notes: %1").arg(k.versiot[v].muistiinpanot.trimmed());
    }
    return rivit.join(QLatin1Char('\n'));
}

} // namespace paja
