#include "harmonia/nuotti.h"

namespace harmonia {

std::optional<Nuotti> Nuotti::luo(Savel savel, Murtoluku alku, Murtoluku kesto, Aani aani) noexcept {
    if (alku < Murtoluku{} || kesto <= Murtoluku{} || !alku.lisaa(kesto))
        return std::nullopt;
    switch (aani) {
        case Aani::S: case Aani::A: case Aani::T: case Aani::B: case Aani::mel:
            return Nuotti(savel, alku, kesto, aani);
    }
    return std::nullopt;
}

bool Nuotti::soi(Murtoluku aika) const noexcept {
    return alku_ <= aika && aika < loppu();
}

bool Nuotti::leikkaa(Murtoluku alku, Murtoluku loppu) const noexcept {
    return alku < loppu && alku_ < loppu && alku < this->loppu();
}

} // namespace harmonia
