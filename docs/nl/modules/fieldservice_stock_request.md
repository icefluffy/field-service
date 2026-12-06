# Voorraadaanvragen op werkorders

`fieldservice_stock_request` · RSN-module (aangepast of ontwikkeld voor RSN)

[Terug naar de inhoud](../README.md)

Materiaal aanvragen vanuit de werkorder via voorraadaanvragen (modules van icefluffy/stock-logistics-request). Menu: Buitendienst > Operaties > Voorraadaanvragen.

## Workflow

1. Op de werkorder (ook in het voorraadblok op de telefoon) materiaal toevoegen: product en hoeveelheid. De aanvraag staat in Concept; alle lijnen van één werkorder komen in één voorraadaanvraagorder (SRO).
2. **Indienen** als de lijst compleet is, door de technieker (op de telefoon onder de materiaallijst) of door dispatcher of magazijnier (tabblad Voorraad van de werkorder of op de aanvraag): status Ingediend. Een product dat daarna nog wordt toegevoegd, komt in een nieuwe aanvraag in Concept, die opnieuw ingediend moet worden.
3. Het magazijn drukt **Bevestigen** op de aanvraag (status Bezig, er komt een levering WH/OUT) en daarna **Bevestigen** op de levering. De aanvraag gaat naar Klaar en de geleverde materialen komen automatisch op het tabblad Boekhouding van de werkorder.
4. **Annuleren** of **Terug naar concept** zolang nodig.

Meldingen naar het magazijn en de coördinatoren: [Meldingen voor voorraadaanvragen](fieldservice_stock_request_notify.md).

Stap voor stap voor het magazijn: [Handleiding magazijn](../handleiding-magazijn.md).

## Rechten

- Voorraadaanvragen: Buitendienst / Gebruiker alleen lezen, Dispatcher alles.
- Een technieker die zelf lijnen toevoegt heeft daarnaast de groep **Gebruiker voorraadaanvragen** (categorie Voorraadaanvraag) nodig.
- De magazijnier heeft **Beheerder voorraadaanvragen** nodig (een gewone gebruiker voorraadaanvragen ziet alleen zijn eigen aanvragen) en **Buitendienst / Gebruiker (alleen eigen documenten)** (anders mislukt Bevestigen met een toegangsfout op de buitendienstlocatie).

## Technische gegevens

- Technische naam: `fieldservice_stock_request`
- Versie: 18.0.1.0.5 (vanaf 1.0.5 krijgt een lijn zonder eenheid de eenheid van het product; daarvoor mislukte materiaal toevoegen op de telefoon voor gebruikers zonder de groep Meeteenheden)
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
