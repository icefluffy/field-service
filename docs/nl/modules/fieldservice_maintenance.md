# Wagons als onderhoudsapparatuur

`fieldservice_maintenance` · OCA-module (aangepast voor RSN)

[Terug naar de inhoud](../README.md)

Koppelt de buitendienst aan de app Onderhoud. Bij RSN is elke wagon (apparatuur in de buitendienst) automatisch ook een stuk apparatuur in Onderhoud (Onderhoud > Apparatuur), met dezelfde naam.

## Wat het doet

- Bij het aanmaken van een wagon wordt de bijhorende onderhoudsapparatuur mee aangemaakt (onderhoudsteam: het standaardteam of een team van het eigen bedrijf).
- Een werkorder van het type Onderhoud maakt een onderhoudsaanvraag aan voor de eerste wagon; een onderhoudsaanvraag op een wagon maakt omgekeerd een werkorder aan (de wagon moet een locatie hebben).
- Velden zoals naam en notitie van de wagon staan technisch op de onderhoudsapparatuur. Daarom gelden de rechten van Onderhoud ook voor wagons.

## Rechten

- Odoo Onderhoud laat gewone interne gebruikers alleen apparatuur zien die ze **volgen**, en alleen lezen. Zonder aanpassing kreeg een technieker daardoor een toegangsfout ('geen lezen-toegang tot Field Service uitrusting') op elke wagon die hij niet volgt, ook bij het openen van Opname wielstellen, JNS-controle of Remtest.
- RSN-aanpassing: Buitendienst / Gebruiker (alleen eigen documenten) en hoger mag alle onderhoudsapparatuur van zijn bedrijven lezen, wijzigen en aanmaken (niet verwijderen), en de onderhoudsaanvragen die bij een werkorder horen. Volgen is niet meer nodig. De regel per bedrijf blijft gelden.
- Onderhoud / Uitrustingsbeheerder blijft nodig om onderhoudsapparatuur te verwijderen en om alle onderhoudsaanvragen te zien.

## Technische gegevens

- Technische naam: `fieldservice_maintenance`
- Versie: 18.0.1.0.6
- Hangt af van: `fieldservice`, `maintenance`
- Na een update: module bijwerken met `fsmupdate.sh` (nieuwe toegangsregels).

### Toegangsrechten (L = lezen, S = schrijven, A = aanmaken, V = verwijderen)

| Model | Groep | L | S | A | V |
|---|---|---|---|---|---|
| `maintenance.equipment` | Buitendienst / Gebruiker (alleen eigen documenten) | ja | ja | ja | - |

### Recordregels

| Regel | Model | Groep | Domein |
|---|---|---|---|
| Field Service users: all equipment | `maintenance.equipment` | Buitendienst / Gebruiker (alleen eigen documenten) | alle (L, S, A) |
| Field Service users: requests of field service orders | `maintenance.request` | Buitendienst / Gebruiker (alleen eigen documenten) | aanvragen met een werkorder (L, S, A) |
