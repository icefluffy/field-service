# Verkoop van buitendienst

`fieldservice_sale` · OCA-module (afhankelijkheid, standaard)

[Terug naar de inhoud](../README.md)

OCA-module: producten die bij verkoop een werkorder aanmaken, en de koppeling verkooporder - werkorder. Maakt de groep Sjablonen Buitendienstwerkorders beheren standaard voor alle interne gebruikers. Afhankelijkheid van Activiteiten.

## Technische gegevens

- Technische naam: `fieldservice_sale`
- Versie: 18.0.1.2.2
- Hangt af van: `fieldservice`, `sale_management`, `fieldservice_account`

### Toegangsrechten (L = lezen, S = schrijven, A = aanmaken, V = verwijderen)

| Model | Groep | L | S | A | V |
|---|---|---|---|---|---|
| `sale.order` | Buitendienst / Gebruiker | ja | - | - | - |
