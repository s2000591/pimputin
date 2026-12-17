#include "harmonia/sointu.h"
#include "harmonia/intervalli.h"

#include <initializer_list>

namespace harmonia {
namespace {
using M = Sointumalli;
using L = Sointulaatu;

// Rakennetaan staattinen sanasto; jokaisessa sävelessä sekä kirjoitettu
// intervallinumero että soiva etäisyys. Ei pelkkää MIDI-maskia.
constexpr SointumallinTiedot tee(M malli, std::string_view paate, L laatu,
                                std::initializer_list<std::string_view> lisat,
                                std::initializer_list<Sointusavel> rakenne) {
    SointumallinTiedot tulos{malli,paate,laatu,{},lisat.size(),{},rakenne.size()};
    std::size_t i = 0;
    for (auto lisa : lisat) tulos.lisat[i++] = lisa;
    i = 0;
    for (auto savel : rakenne) tulos.rakenne[i++] = savel;
    return tulos;
}

constexpr std::array<SointumallinTiedot,30> sanasto{{
    tee(M::kvintti, "5", L::kvintti, {}, {{1,0,false}, {5,7,false}}),
    tee(M::duuri, "", L::duuri, {}, {{1,0,false}, {3,4,false}, {5,7,true}}),
    tee(M::molli, "m", L::molli, {}, {{1,0,false}, {3,3,false}, {5,7,true}}),
    tee(M::dim, "dim", L::vahennetty, {}, {{1,0,false}, {3,3,false}, {5,6,false}}),
    tee(M::aug, "aug", L::ylinouseva, {}, {{1,0,false}, {3,4,false}, {5,8,false}}),
    tee(M::sus2, "sus2", L::sus2, {}, {{1,0,false}, {2,2,false}, {5,7,false}}),
    tee(M::sus4, "sus4", L::sus4, {}, {{1,0,false}, {4,5,false}, {5,7,false}}),
    tee(M::duuri6, "6", L::duuri, {"6"}, {{1,0,false}, {3,4,false}, {5,7,true}, {6,9,false}}),
    tee(M::molli6, "m6", L::molli, {"6"}, {{1,0,false}, {3,3,false}, {5,7,true}, {6,9,false}}),
    tee(M::dom7, "7", L::duuri, {"7"}, {{1,0,false}, {3,4,false}, {5,7,true}, {7,10,false}}),
    tee(M::maj7, "maj7", L::duuri, {"maj7"}, {{1,0,false}, {3,4,false}, {5,7,true}, {7,11,false}}),
    tee(M::m7, "m7", L::molli, {"7"}, {{1,0,false}, {3,3,false}, {5,7,true}, {7,10,false}}),
    tee(M::mMaj7, "mMaj7", L::molli, {"maj7"}, {{1,0,false}, {3,3,false}, {5,7,true}, {7,11,false}}),
    tee(M::m7b5, "m7b5", L::vahennetty, {"7"}, {{1,0,false}, {3,3,false}, {5,6,false}, {7,10,false}}),
    tee(M::dim7, "dim7", L::vahennetty, {"dim7"}, {{1,0,false}, {3,3,false}, {5,6,false}, {7,9,false}}),
    tee(M::aug7, "aug7", L::ylinouseva, {"7"}, {{1,0,false}, {3,4,false}, {5,8,false}, {7,10,false}}),
    tee(M::augMaj7, "augMaj7", L::ylinouseva, {"maj7"}, {{1,0,false}, {3,4,false}, {5,8,false}, {7,11,false}}),
    tee(M::dom7sus4, "7sus4", L::sus4, {"7"}, {{1,0,false}, {4,5,false}, {5,7,false}, {7,10,false}}),
    tee(M::add9, "add9", L::duuri, {"add9"}, {{1,0,false}, {3,4,false}, {5,7,true}, {9,14,false}}),
    tee(M::madd9, "madd9", L::molli, {"add9"}, {{1,0,false}, {3,3,false}, {5,7,true}, {9,14,false}}),
    tee(M::duuri69, "6/9", L::duuri, {"6", "add9"}, {{1,0,false}, {3,4,false}, {5,7,true}, {6,9,false}, {9,14,false}}),
    tee(M::dom9, "9", L::duuri, {"7", "9"}, {{1,0,false}, {3,4,false}, {5,7,true}, {7,10,false}, {9,14,false}}),
    tee(M::maj9, "maj9", L::duuri, {"maj7", "9"}, {{1,0,false}, {3,4,false}, {5,7,true}, {7,11,false}, {9,14,false}}),
    tee(M::m9, "m9", L::molli, {"7", "9"}, {{1,0,false}, {3,3,false}, {5,7,true}, {7,10,false}, {9,14,false}}),
    tee(M::dom7b9, "7b9", L::duuri, {"7", "b9"}, {{1,0,false}, {3,4,false}, {5,7,true}, {7,10,false}, {9,13,false}}),
    tee(M::dom7sharp9, "7#9", L::duuri, {"7", "#9"}, {{1,0,false}, {3,4,false}, {5,7,true}, {7,10,false}, {9,15,false}}),
    tee(M::dom11, "11", L::duuri, {"7", "9", "11"}, {{1,0,false}, {3,4,false}, {5,7,true}, {7,10,false}, {9,14,false}, {11,17,false}}),
    tee(M::dom13, "13", L::duuri, {"7", "9", "11", "13"}, {{1,0,false}, {3,4,false}, {5,7,true}, {7,10,false}, {9,14,false}, {11,17,false}, {13,21,false}}),
    tee(M::maj7sharp11, "maj7#11", L::duuri, {"maj7", "#11"}, {{1,0,false}, {3,4,false}, {5,7,true}, {7,11,false}, {11,18,false}}),
    tee(M::m11, "m11", L::molli, {"7", "9", "11"}, {{1,0,false}, {3,3,false}, {5,7,true}, {7,10,false}, {9,14,false}, {11,17,false}}),
}};

// Oktaavi 4 on riittävän kaukana MIDI-rajoista kaikille 30 mallille.
// Hyödynnetään samaa kirjoitusasun säilyttävää transponointia kuin muu ydin.
std::optional<Savelluokka> siirra(Savelluokka perus, Sointusavel savel) noexcept {
    const auto alku = Savel::luo(perus.kirjain(), perus.muunnos(), 4);
    if (!alku) return std::nullopt;
    const auto tulos = transponoi(*alku, savel.aste-1, savel.puolisavelet);
    if (!tulos) return std::nullopt;
    return tulos->kirjoitettu_savelluokka();
}
}

std::span<const SointumallinTiedot> sointumallit() noexcept {
    return sanasto;
}

const SointumallinTiedot* sointumallin_tiedot(Sointumalli malli) noexcept {
    for (const auto& tiedot : sanasto)
        if (tiedot.malli == malli) return &tiedot;
    return nullptr;
}

std::optional<Sointu> Sointu::luo(Savelluokka perus, Sointumalli malli,
                                  std::optional<Savelluokka> basso) noexcept {
    const auto* tiedot = sointumallin_tiedot(malli);
    if (!tiedot) return std::nullopt;
    for (const auto savel : tiedot->savelet())
        if (!siirra(perus,savel)) return std::nullopt;
    return Sointu(perus,malli,basso);
}

Sointulaatu Sointu::laatu() const noexcept {
    return sointumallin_tiedot(malli_)->laatu;
}

std::span<const std::string_view> Sointu::lisat() const noexcept {
    return sointumallin_tiedot(malli_)->lisasavelet();
}

std::vector<Savelluokka> Sointu::savelluokat() const {
    std::vector<Savelluokka> tulos;
    const auto rakenne = sointumallin_tiedot(malli_)->savelet();
    tulos.reserve(rakenne.size());
    // Luonti on tarkistanut jokaisen kirjoitusasun.
    for (auto savel : rakenne) tulos.push_back(*siirra(perus_,savel));
    return tulos;
}

std::string Sointu::merkki() const {
    std::string tulos = perus_.nimi();
    tulos += sointumallin_tiedot(malli_)->paate;
    if (basso_ && *basso_ != perus_) {
        tulos += '/';
        tulos += basso_->nimi();
    }
    return tulos;
}

std::optional<int> Sointu::kaannos() const noexcept {
    if (!basso_) return 0;
    const int ero = (basso_->numero() - perus_.numero() + 12) % 12;
    int indeksi = 0;
    for (auto savel : sointumallin_tiedot(malli_)->savelet()) {
        if (savel.puolisavelet % 12 == ero) return indeksi;
        ++indeksi;
    }
    return std::nullopt;
}

} // namespace harmonia
