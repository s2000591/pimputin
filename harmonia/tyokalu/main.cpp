#include "harmonia/json.h"

#include <iostream>
#include <string>

int main(int argc,char** argv) {
    using namespace harmonia;
    if (argc!=2) {
        const Json virhe={{"schema",1},{"ok",false},{"virhe",{{"koodi","virheellinen_komento"},
            {"viesti","Usage: harmonia-cli OPERATION < request.json"}}}};
        std::cout << virhe.dump() << '\n';
        return 2;
    }
    // Rajattu stdin-luku, ei tiedostoja tai verkkoa ytimessä.
    constexpr std::size_t raja=1024u*1024u;
    std::string pyynto;
    char merkki=0;
    while (pyynto.size()<=raja && std::cin.get(merkki)) pyynto.push_back(merkki);
    const auto vastaus=aja_json(argv[1],pyynto);
    std::cout << vastaus.dump(-1,' ',true) << '\n';
    return vastaus["ok"].get<bool>() ? 0 : 1;
}
