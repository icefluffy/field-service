# Voorraad op werkorders

`fieldservice_stock` · OCA-module (afhankelijkheid, standaard)

[Terug naar de inhoud](../README.md)

Koppelt de logistiek aan de werkorder: magazijn, leveringen en retouren per werkorder. Menu's: Buitendienst > Stamgegevens > Producten en Rapportering > Voorraad.

Gebruik: op de werkorder het tabblad Voorraad met magazijn; leveringen naar de klant (uitgaand) zijn de basis voor 'Geleverde materialen overnemen' (`fieldservice_stock_account`).

## Rechten

Leveringen valideren vraagt Voorraad-rechten (Voorraad / Gebruiker) in Odoo.

## Technische gegevens

- Technische naam: `fieldservice_stock`
- Versie: 18.0.2.0.1
- Hangt af van: `fieldservice`, `stock`
- Menu's:
  - Buitendienst > Stamgegevens > Producten
  - Buitendienst > Rapportering > Voorraad

### Toegangsrechten (L = lezen, S = schrijven, A = aanmaken, V = verwijderen)

| Model | Groep | L | S | A | V |
|---|---|---|---|---|---|
| `stock.move` | Portaalgebruiker | ja | ja | - | - |
| `product.product` | Portaalgebruiker | ja | - | - | - |
| `product.template` | Portaalgebruiker | ja | - | - | - |
| `uom.uom` | Portaalgebruiker | ja | - | - | - |
