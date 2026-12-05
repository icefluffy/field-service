# Voorraad in voertuigen

`fieldservice_vehicle_stock` · RSN-module (aangepast of ontwikkeld voor RSN)

[Terug naar de inhoud](../README.md)

Elk voertuig krijgt een eigen voorraadlocatie (verplicht veld Voorraadlocatie op het voertuig). Leveringen van een werkorder worden aan het voertuig van de werkorder gekoppeld, zodat het materiaal via de voorraad van het voertuig loopt.

Rechten: Voertuigen beheren en Voorraad-rechten voor de leveringen.

## Technische gegevens

- Technische naam: `fieldservice_vehicle_stock`
- Versie: 18.0.1.0.2
- Hangt af van: `stock`, `fieldservice_vehicle`, `fieldservice_stock`

### Toegangsrechten (L = lezen, S = schrijven, A = aanmaken, V = verwijderen)

| Model | Groep | L | S | A | V |
|---|---|---|---|---|---|
| `stock.picking` | Buitendienst / Gebruiker | ja | ja | ja | - |
| `stock.move` | Buitendienst / Gebruiker | ja | ja | ja | - |
| `stock.move.line` | Buitendienst / Gebruiker | ja | ja | ja | - |
