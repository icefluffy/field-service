# Klantorders

`fieldservice_client_order` · RSN-module (aangepast of ontwikkeld voor RSN)

[Terug naar de inhoud](../README.md)

Een **klantorder** groepeert de dossiers (één per wagon) van één aanvraag van een klant (bestelling, e-mail, telefoon) onder één klantreferentie, met één gezamenlijke factuur.

Menu: Dossiers > Klantorders (ook op het dashboard).

## Workflow

1. Nieuwe klantorder: nummer CO/00001, klant, klantreferentie, contact, ontvangst- en planningsdatum, team, coördinator en de vraag van de klant (e-mail plakken, origineel als bijlage in de chatter).
2. **Wagons toevoegen**: meerdere wagons kiezen > **Dossiers aanmaken**. Per wagon komt er een dossier met de klant en referentie van de klantorder.
3. Uitvoeren via de dossiers en hun werkorders. De klantorder gaat automatisch naar In uitvoering zodra één dossier in uitvoering is.
4. **Factuur aanmaken** > **Conceptfactuur aanmaken**: één conceptfactuur voor de voltooide werkorders van alle dossiers, met een sectie per dossier (dossier - wagon), de klantreferentie als factuurreferentie en de klantorder als oorsprong. Niet voltooide, al gefactureerde of werkorders zonder factureerbare lijnen worden getoond maar zijn niet selecteerbaar.
5. **Afsluiten** (of **Heropenen**).

Statussen: Open > In uitvoering > Afgesloten (plus Geannuleerd).

Regels: één klant per klantorder; een referentie mag per klant maar één keer gebruikt worden. De klantreferentie wordt gesynchroniseerd naar alle dossiers en hun niet afgesloten werkorders; op een gekoppeld dossier is ze alleen-lezen.

## Rechten

Buitendienst / Gebruiker: lezen, wijzigen, aanmaken. Verwijderen: Manager. Voor de factuur: zie Facturatie.

## Technische gegevens

- Technische naam: `fieldservice_client_order`
- Versie: 18.0.1.2.1
- Hangt af van: `fieldservice_dossier`
- Menu's:
  - Dossiers > Klantorders
  - Dossiers > Dashboard > Klantorders

### Toegangsrechten (L = lezen, S = schrijven, A = aanmaken, V = verwijderen)

| Model | Groep | L | S | A | V |
|---|---|---|---|---|---|
| `fsm.client.order` | Buitendienst / Gebruiker | ja | ja | ja | - |
| `fsm.client.order` | Buitendienst / Manager | ja | ja | ja | ja |
| `fsm.client.order.dossier.wizard` | Buitendienst / Gebruiker | ja | ja | ja | ja |
| `fsm.client.order.invoice.wizard` | Buitendienst / Gebruiker | ja | ja | ja | ja |
| `fsm.client.order.invoice.wizard.line` | Buitendienst / Gebruiker | ja | ja | ja | ja |

### Recordregels

- FSM Client Order: multi-company: alleen records van de bedrijven die de gebruiker actief heeft geselecteerd; geldt voor alle gebruikers (globale regel).
