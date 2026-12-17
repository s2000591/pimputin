#pragma once

#include <compare>
#include <cstdint>
#include <optional>
#include <string>
#include <string_view>

namespace harmonia {

// Tarkka neljäsosayksikkö, supistettu ja nimittäjä positiivinen.
// Osoittaja ja nimittäjä ovat 32-bittisiä; laskut tehdään 64-bittisinä.
struct Murtoluku {
    // Oletusarvo 0/1.
    Murtoluku() noexcept = default;
    // Esim. luo(2, 6) = 1/3; luo(1, 0) hylätään.
    static std::optional<Murtoluku> luo(std::int64_t osoittaja, std::int64_t nimittaja = 1) noexcept;
    // Kanoninen tekstimuoto, esim. "3/2", "-1/3" tai "0".
    // Virheellinen tai ei-kanoninen teksti palauttaa tyhjän.
    static std::optional<Murtoluku> tekstista(std::string_view teksti) noexcept;
    // Esim. 1/3:n osoittaja on 1.
    std::int32_t osoittaja() const noexcept { return osoittaja_; }
    // Esim. 1/3:n nimittäjä on 3.
    std::int32_t nimittaja() const noexcept { return nimittaja_; }
    // Supistettu tekstiesitys, kokonaisluvusta ilman /1-osaa.
    std::string teksti() const;
    // Esim. 1/3 + 1/6 = 1/2; liian suuri tulos hylätään.
    std::optional<Murtoluku> lisaa(Murtoluku toinen) const noexcept;
    // Esim. 1/3 - 1/2 = -1/6.
    std::optional<Murtoluku> vahenna(Murtoluku toinen) const noexcept;
    // Supistetun muodon yhtäsuuruus: 2/6 = 1/3.
    bool operator==(const Murtoluku&) const noexcept = default;
    // Tarkka lukuarvojärjestys, esim. 1/3 < 1/2.
    std::strong_ordering operator<=>(const Murtoluku& toinen) const noexcept;

private:
    Murtoluku(std::int32_t osoittaja, std::int32_t nimittaja) noexcept
        : osoittaja_(osoittaja), nimittaja_(nimittaja) {}
    std::int32_t osoittaja_ = 0;
    std::int32_t nimittaja_ = 1;
};

} // namespace harmonia
