#include "harmonia/savellaji.h"

namespace harmonia {
namespace {
constexpr std::string_view kirjaimet = "CDEFGAB";
constexpr std::array<int, 7> luonnolliset{0, 2, 4, 5, 7, 9, 11};
// Luonnollisten perussävelten duurietumerkinnät kvinttiympyrällä.
constexpr std::array<int, 7> duurietumerkit{0, 2, 4, -1, 1, 3, 5};

struct AsteikonRakenne {
    std::array<int, 7> valit;
    int etumerkkisiirtyma;
};

std::optional<AsteikonRakenne> rakenne(Asteikko asteikko) noexcept {
    // Puolisävelet perussävelestä ja etumerkinnän ero saman perussävelen duuriin.
    switch (asteikko) {
        case Asteikko::duuri:              return AsteikonRakenne{{0,2,4,5,7,9,11}, 0};
        case Asteikko::luonnollinen_molli: return AsteikonRakenne{{0,2,3,5,7,8,10},-3};
        case Asteikko::harmoninen_molli:   return AsteikonRakenne{{0,2,3,5,7,8,11},-3};
        case Asteikko::melodinen_molli:    return AsteikonRakenne{{0,2,3,5,7,9,11},-3};
        case Asteikko::doorinen:           return AsteikonRakenne{{0,2,3,5,7,9,10},-2};
        case Asteikko::fryyginen:          return AsteikonRakenne{{0,1,3,5,7,8,10},-4};
        case Asteikko::lyydinen:           return AsteikonRakenne{{0,2,4,6,7,9,11}, 1};
        case Asteikko::miksolyydinen:      return AsteikonRakenne{{0,2,4,5,7,9,10},-1};
        case Asteikko::lokrinen:           return AsteikonRakenne{{0,1,3,5,6,8,10},-5};
    }
    return std::nullopt;
}

int kirjainindeksi(Savelluokka savel) noexcept {
    return static_cast<int>(kirjaimet.find(savel.kirjain()));
}
}

std::optional<Savellaji> Savellaji::luo(Savelluokka perus, Asteikko asteikko) noexcept {
    const auto malli = rakenne(asteikko);
    if (!malli) return std::nullopt;
    const int alku = kirjainindeksi(perus);
    const int etumerkit = duurietumerkit[alku] + 7 * perus.muunnos()
                          + malli->etumerkkisiirtyma;
    if (etumerkit < -7 || etumerkit > 7) return std::nullopt;

    // Käytetään absoluuttista luonnollista korkeutta, ei moduloa etumerkille:
    // esim. B# ja C eivät vaihdu toisikseen oktaavirajalla.
    const int korkeus = luonnolliset[alku] + perus.muunnos();
    std::array<Savelluokka, 7> savelet{perus,perus,perus,perus,perus,perus,perus};
    for (int i = 0; i < 7; ++i) {
        const int askel = alku + i;
        const int kirjain = askel % 7;
        const int luontainen = luonnolliset[kirjain] + 12 * (askel / 7);
        const auto savel = Savelluokka::luo(kirjaimet[kirjain],
                                         korkeus + malli->valit[i] - luontainen);
        if (!savel) return std::nullopt;
        savelet[i] = *savel;
    }
    return Savellaji(perus, asteikko, etumerkit, savelet);
}

Aste Savellaji::aste(Savelluokka savel) const noexcept {
    const int askel = (kirjainindeksi(savel) - kirjainindeksi(perus_) + 7) % 7;
    return {askel + 1, savel.muunnos() - savelet_[askel].muunnos()};
}

} // namespace harmonia
