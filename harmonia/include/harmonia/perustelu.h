#pragma once

#include <string>

namespace harmonia {

// Koneluettava pisteytyksen tekijä ja sen vaikutus.
// Esim. {"kirjoitusasun_poikkeama", -1.0}.
struct Perustelu {
    std::string tekija;
    double paino;
    bool operator==(const Perustelu&) const noexcept = default;
};

} // namespace harmonia
