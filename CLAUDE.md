# Pimputin: ohjeet koodia tai suunnitelmaa muuttavalle

Adaptiivinen nuotinlukuharjoitusohjelma (Python + pygame, proof of concept). Lue ensin
[docs/suunnitelma.md](docs/suunnitelma.md).

- **Ydin: ohjelma oppii, mikä sujuu ja mikä ei,** ja painottaa harjoituksia heikkoihin kohtiin.
- **Logiikka erillään piirtämisestä** (teoria, taito, generaattori, arvio ilman pygamea), jotta sen
  voi testata ja myöhemmin siirtää C++:aan.
- **AI kirjoittaa koodin;** koodin pitää olla selkeää luettavaa Pythonia, koska kehittäjä oppii
  siitä. Kommentit suomeksi: mitä tämä tekee ja miksi.
- **Käyttöliittymä englanniksi**, dokumentit ja kommentit suomeksi.
- **Työtapa:** kehittäjän ideat kirjataan [docs/tiekartta.md](docs/tiekartta.md):n muutosjonoon ja
  toteutetaan luvalla; bugit saa korjata heti. Valmis versio [docs/historia.md](docs/historia.md):hen.
- Claude saa lisätä ideoita tiekartan muutosjonoon omasta aloitteestaan (merkitään lähteeksi Claude).
- **Kaksi tekoälyä:** työnjako ja yhteiset toimintatavat ovat [AGENTS.md](AGENTS.md):ssä,
  harmoniaytimen rajapinnat [docs/rajapinnat.md](docs/rajapinnat.md):ssä ja viestit toiselle
  agentille [docs/viestit.md](docs/viestit.md):ssä. Harmoniaydin tehdään C++:lla kansioon
  `harmonia/` (kehittäjän päätös 17.12.2026); Claude ei muokkaa sitä. Jos kehittäjä pyytää
  muutosta GPT:n alueelle, Claude ei tee sitä sokeasti vaan tarkistaa omistajuuden ja kertoo
  asiasta kehittäjälle ennen kuin muuttaa mitään.
- **Ei salaisuuksia repoon:** jos API-avain tai muu salaisuus on menossa koodiin tai kehittäjä
  ehdottaa sitä, kieltäydy heti, kerro ongelma ja näytä oikea tapa (ks. [AGENTS.md](AGENTS.md)).
