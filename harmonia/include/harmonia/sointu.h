#pragma once

#include "harmonia/savel.h"
#include <array>
#include <cstddef>
#include <span>
#include <vector>

namespace harmonia {

// Kanoninen mallitunniste; laatu ja lisäsävelet johdetaan siitä.
enum class Sointumalli {
    kvintti,
    duuri,
    molli,
    dim,
    aug,
    sus2,
    sus4,
    duuri6,
    molli6,
    dom7,
    maj7,
    m7,
    mMaj7,
    m7b5,
    dim7,
    aug7,
    augMaj7,
    dom7sus4,
    add9,
    madd9,
    duuri69,
    dom9,
    maj9,
    m9,
    dom7b9,
    dom7sharp9,
    dom11,
    dom13,
    maj7sharp11,
    m11
};
enum class Sointulaatu { kvintti, duuri, molli, vahennetty, ylinouseva, sus2, sus4 };

struct Sointusavel {
    int aste;          // Esim. #11 on aste 11.
    int puolisavelet;  // #11 = 18 puolisäveltä pohjasta.
    // Tämän mallin sävelen saa jättää pois valinnaisessa vajaassa tunnistuksessa.
    bool poisjatettavissa;
    bool operator==(const Sointusavel&) const noexcept = default;
};

struct SointumallinTiedot {
    Sointumalli malli;
    std::string_view paate;
    Sointulaatu laatu;
    std::array<std::string_view,4> lisat;
    std::size_t lisien_maara;
    std::array<Sointusavel,7> rakenne;
    std::size_t savelten_maara;
    // Esim. duurin kolme säveltä, ei tyhjiä taulukon loppupaikkoja.
    std::span<const Sointusavel> savelet() const noexcept {
        return std::span<const Sointusavel>(rakenne).first(savelten_maara);
    }
    // Esim. maj9: maj7, 9.
    std::span<const std::string_view> lisasavelet() const noexcept {
        return std::span<const std::string_view>(lisat).first(lisien_maara);
    }
};

// Hyväksytyt 30 mallia, vakaa järjestys ja vain lukuoikeus.
std::span<const SointumallinTiedot> sointumallit() noexcept;
// Esim. maj7:n pääte on "maj7"; tuntematon tunniste palauttaa nullptr.
const SointumallinTiedot* sointumallin_tiedot(Sointumalli malli) noexcept;

struct Sointu {
    // Esim. A + m7 + G = Am7/G. Tyhjä, jos mallia ei tunneta tai
    // kirjoitusasu vaatisi yli kaksinkertaisia etumerkkejä.
    static std::optional<Sointu> luo(Savelluokka perus, Sointumalli malli,
                                     std::optional<Savelluokka> basso = std::nullopt) noexcept;
    // Kirjoitettu perussävel, esim. A.
    Savelluokka perus() const noexcept { return perus_; }
    // Kanoninen mallitunniste, esim. m7.
    Sointumalli malli() const noexcept { return malli_; }
    // Laatu on johdettu mallista, esim. m7b5 -> vähennetty.
    Sointulaatu laatu() const noexcept;
    // Esim. m7:n lisät = ["7"].
    std::span<const std::string_view> lisat() const noexcept;
    // Annettu kirjoitettu basso, tai tyhjä kun bassoa ei annettu.
    std::optional<Savelluokka> basso() const noexcept { return basso_; }
    // Täyden mallin kirjoitetut sävelluokat pohjasta alkaen, ei bassolisää.
    std::vector<Savelluokka> savelluokat() const;
    // Sointumerkki näyttöön, esim. Am7/G tai C6/9. Ei jäsennysrajapinta.
    std::string merkki() const;
    // Pohja = 0, terssi = 1 kolmisoinnussa; astejärjestyksen indeksi.
    // Sointuun kuulumaton basso -> tyhjä. Enharmoninen basso verrataan soivana.
    std::optional<int> kaannos() const noexcept;
    // Sama kirjoitettu pohja, malli ja mahdollinen basso.
    bool operator==(const Sointu&) const noexcept = default;

private:
    Sointu(Savelluokka perus, Sointumalli malli, std::optional<Savelluokka> basso) noexcept
        : perus_(perus), malli_(malli), basso_(basso) {}
    Savelluokka perus_;
    Sointumalli malli_;
    std::optional<Savelluokka> basso_;
};

} // namespace harmonia
