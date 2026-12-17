#pragma once

#include "harmonia/sointu.h"
#include "harmonia/perustelu.h"
#include <cstdint>

namespace harmonia {

struct Sointuehdokas {
    Sointu sointu;
    double pisteet; // Suhteellinen sijoitus, ei todennäköisyys.
    std::vector<Perustelu> perustelut;
    bool kirjoitusasu_tasmaa;
    // Varataan tulevaan vajaiden sointujen tunnistukseen.
    // 0.1:n täsmällisessä tunnistuksessa lista on aina tyhjä.
    std::vector<Sointusavel> puuttuvat;
    bool operator==(const Sointuehdokas&) const noexcept = default;
};

struct Saveljoukko {
    // Alkuperäiset sävelet oktaaveineen, järjestyksineen ja toistoineen.
    std::vector<Savel> savelet;
    // Bitit 0...11 vastaavat soivia sävelluokkia C...B; ylemmät bitit nollia.
    std::uint16_t savelluokkajoukko;
    // Alin todellinen soiva sävel; tasatilanteessa alempi diatoninen indeksi.
    // Tyhjällä syötteellä ei bassoa.
    std::optional<Savel> basso;
    // Kuusi lukua IC1...IC6; vain eri sävelluokkien järjestämättömät parit.
    // C–E–G antaa {0,0,1,1,1,0}.
    std::array<int,6> intervalliluokat;
    std::vector<Sointuehdokas> vaihtoehdot;
};

// Palauttaa kaikki täsmälliset, kirjoitusasultaan esitettävissä olevat mallit.
// Ei päättele puuttuvia sointusäveliä tai erillistä sointuun kuulumatonta bassoa.
// Esim. C E G A -> C6 ja Am7 sekä muut täsmälliset tulkinnat.
// Tyhjä lista on kelvollinen tulos, ei virhe.
std::vector<Sointuehdokas> tunnista_sointu(std::span<const Savel> savelet);

// Esim. C4 Db4 D4 -> klusteri, vektori {2,1,0,0,0,0}, ei keksittyä sointua.
// Tyhjä syöte erotetaan nimeämättömästä soinnista savelet-kentän avulla.
Saveljoukko analysoi_saveljoukko(std::span<const Savel> savelet);

} // namespace harmonia
