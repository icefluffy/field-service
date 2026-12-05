# Routes en dagroutes

`fieldservice_route` · OCA-module (afhankelijkheid, standaard)

[Terug naar de inhoud](../README.md)

OCA-module voor routes en dagroutes (planning van een rit per dag langs meerdere werkorders). Menu's: Dagroutes (Dashboard, Operaties, Rapportering), Stamgegevens > Routes, Configuratie > Routedagen. Nodig als afhankelijkheid van `fieldservice_sale_stock_route`; door RSN niet actief gebruikt.

## Technische gegevens

- Technische naam: `fieldservice_route`
- Versie: 18.0.1.0.1
- Hangt af van: `fieldservice`
- Menu's:
  - Buitendienst > Dashboard > Dagroutes
  - Buitendienst > Operaties > Dagroutes
  - Buitendienst > Stamgegevens > Routes
  - Buitendienst > Rapportering > Dagroutes
  - Buitendienst > Configuratie > Routedagen

### Toegangsrechten (L = lezen, S = schrijven, A = aanmaken, V = verwijderen)

| Model | Groep | L | S | A | V |
|---|---|---|---|---|---|
| `fsm.route` | Buitendienst / Gebruiker | ja | - | - | - |
| `fsm.route` | Buitendienst / Dispatcher | ja | ja | ja | ja |
| `fsm.route.day` | Buitendienst / Gebruiker | ja | - | - | - |
| `fsm.route.day` | Buitendienst / Manager | ja | ja | - | - |
| `fsm.route.dayroute` | Buitendienst / Gebruiker | ja | ja | - | - |
| `fsm.route.dayroute` | Buitendienst / Dispatcher | ja | ja | ja | ja |
| `fsm.route.dayroute` | Portaalgebruiker | ja | ja | ja | - |
| `ir.sequence` | Portaalgebruiker | ja | - | - | - |
