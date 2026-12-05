# Voorraadaanvragen op werkorders

`fieldservice_stock_request` · RSN-module (aangepast of ontwikkeld voor RSN)

[Terug naar de inhoud](../README.md)

Materiaal aanvragen vanuit de werkorder via voorraadaanvragen (modules van icefluffy/stock-logistics-request). Menu: Buitendienst > Operaties > Voorraadaanvragen.

## Workflow

1. Op de werkorder (ook in het voorraadblok op de telefoon) materiaal toevoegen: product en hoeveelheid.
2. **Indienen**: de aanvraag gaat naar het magazijn, dat een levering maakt.
3. Het magazijn valideert de levering. Geleverde materialen kunnen daarna naar het tabblad Boekhouding worden overgenomen.
4. **Annuleren** of **Terug naar concept** zolang nodig.

## Rechten

- Voorraadaanvragen: Buitendienst / Gebruiker alleen lezen, Dispatcher alles.
- Een technieker die zelf lijnen toevoegt heeft daarnaast de groep **Stock Request User** (categorie Voorraadaanvraag) nodig.

## Technische gegevens

- Technische naam: `fieldservice_stock_request`
- Versie: 18.0.1.0.4
- Hangt af van: `fieldservice_stock`, `stock_request_direction`, `stock_request_picking_type`, `stock_request_submit`
- Menu's:
  - Buitendienst > Operaties > Voorraadaanvragen

### Toegangsrechten (L = lezen, S = schrijven, A = aanmaken, V = verwijderen)

| Model | Groep | L | S | A | V |
|---|---|---|---|---|---|
| `stock.request.allocation` | Interne gebruiker | ja | - | - | - |
| `stock.request.allocation` | Portaalgebruiker | ja | - | - | - |
| `stock.request` | Buitendienst / Gebruiker | ja | - | - | - |
| `stock.request` | Buitendienst / Dispatcher | ja | ja | ja | ja |
| `stock.request` | Portaalgebruiker | ja | - | - | - |
| `stock.move.line` | Portaalgebruiker | ja | - | - | - |
