#include "harmonia/murtoluku.h"

#include <charconv>
#include <limits>
#include <numeric>
#include <system_error>

namespace harmonia {
namespace {
// INT64_MIN:n itseisarvo ei mahdu allekirjoitettuun kokonaislukuun.
std::uint64_t itseisarvo(std::int64_t luku) noexcept {
    return luku < 0 ? std::uint64_t{0} - static_cast<std::uint64_t>(luku)
                    : static_cast<std::uint64_t>(luku);
}

std::optional<std::int64_t> kokonaisluku(std::string_view teksti) noexcept {
    if (teksti.empty()) return std::nullopt;
    if ((teksti.front() == '0' && teksti.size() > 1) || teksti.starts_with("-0"))
        return std::nullopt;
    std::int64_t luku = 0;
    const auto loppu = teksti.data() + teksti.size();
    const auto tulos = std::from_chars(teksti.data(), loppu, luku);
    if (tulos.ec != std::errc{} || tulos.ptr != loppu) return std::nullopt;
    return luku;
}
}

std::optional<Murtoluku> Murtoluku::luo(std::int64_t osoittaja, std::int64_t nimittaja) noexcept {
    if (nimittaja == 0) return std::nullopt;
    if (osoittaja == 0) return Murtoluku{};
    const bool negatiivinen = (osoittaja < 0) != (nimittaja < 0);
    auto a = itseisarvo(osoittaja);
    auto b = itseisarvo(nimittaja);
    const auto jakaja = std::gcd(a, b);
    a /= jakaja;
    b /= jakaja;
    constexpr auto maksimi = static_cast<std::uint64_t>(std::numeric_limits<std::int32_t>::max());
    if (b > maksimi || a > maksimi + (negatiivinen ? 1u : 0u)) return std::nullopt;
    const auto signed_a = negatiivinen ? -static_cast<std::int64_t>(a) : static_cast<std::int64_t>(a);
    return Murtoluku(static_cast<std::int32_t>(signed_a), static_cast<std::int32_t>(b));
}

std::optional<Murtoluku> Murtoluku::tekstista(std::string_view teksti) noexcept {
    const auto raja = teksti.find('/');
    const auto a = kokonaisluku(teksti.substr(0, raja));
    if (!a) return std::nullopt;
    if (raja == std::string_view::npos) return luo(*a);
    const auto b = kokonaisluku(teksti.substr(raja + 1));
    if (!b || *b <= 1) return std::nullopt;
    const auto tulos = luo(*a, *b);
    // Tekstimuoto on yksikäsitteinen: ei supistamattomia lukuja eikä /1:tä.
    if (!tulos || tulos->osoittaja() != *a || tulos->nimittaja() != *b)
        return std::nullopt;
    return tulos;
}

std::string Murtoluku::teksti() const {
    auto tulos = std::to_string(osoittaja_);
    if (nimittaja_ != 1) tulos += "/" + std::to_string(nimittaja_);
    return tulos;
}

std::optional<Murtoluku> Murtoluku::lisaa(Murtoluku toinen) const noexcept {
    // Kahden 32-bittisen tulon summa mahtuu 64 bittiin, kun nimittäjät
    // ovat positiivisia. Supistetaan ennen 32-bittiseen muotoon palaamista.
    const auto a = static_cast<std::int64_t>(osoittaja_) * toinen.nimittaja_
                 + static_cast<std::int64_t>(toinen.osoittaja_) * nimittaja_;
    const auto b = static_cast<std::int64_t>(nimittaja_) * toinen.nimittaja_;
    return luo(a, b);
}

std::optional<Murtoluku> Murtoluku::vahenna(Murtoluku toinen) const noexcept {
    const auto a = static_cast<std::int64_t>(osoittaja_) * toinen.nimittaja_
                 - static_cast<std::int64_t>(toinen.osoittaja_) * nimittaja_;
    const auto b = static_cast<std::int64_t>(nimittaja_) * toinen.nimittaja_;
    return luo(a, b);
}

std::strong_ordering Murtoluku::operator<=>(const Murtoluku& toinen) const noexcept {
    return (static_cast<std::int64_t>(osoittaja_) * toinen.nimittaja_)
       <=> (static_cast<std::int64_t>(toinen.osoittaja_) * nimittaja_);
}

} // namespace harmonia
