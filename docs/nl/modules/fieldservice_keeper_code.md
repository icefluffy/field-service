# Houdercodes

`fieldservice_keeper_code` · RSN-module (aangepast of ontwikkeld voor RSN)

[Terug naar de inhoud](../README.md)

Houdercodes (de markering van de houder op de wagon). Een houder (contact) kan meerdere codes hebben, elke code hoort bij precies één houder. Codes staan in hoofdletters en zijn uniek.

## Gebruik

- Beheer: Buitendienst > Stamgegevens > Houdercodes, op het contact van de houder (tabblad Houdercodes) of rechtstreeks vanuit een wagon of ingangskeuring.
- Wagon: 'Houdercode' onder Beheerd door. Een code kiezen vult de houder in; met een gekozen houder toont de lijst alleen diens codes.
- Ingangskeuring: dezelfde houdercode, gedeeld met de wagon. Voltooide keuringen behouden de code waarmee ze werden ingevuld. De code is niet verplicht.

## Rechten

Buitendienst / Gebruiker: lezen, wijzigen, aanmaken. Verwijderen: Manager.

## Technische gegevens

- Technische naam: `fieldservice_keeper_code`
- Versie: 18.0.1.0.0
- Hangt af van: `fieldservice`, `fieldservice_dossier_wagon_intake`
- Menu's:
  - Buitendienst > Stamgegevens > Houdercodes

### Toegangsrechten (L = lezen, S = schrijven, A = aanmaken, V = verwijderen)

| Model | Groep | L | S | A | V |
|---|---|---|---|---|---|
| `fsm.keeper.code` | Buitendienst / Gebruiker | ja | ja | ja | - |
| `fsm.keeper.code` | Buitendienst / Manager | ja | ja | ja | ja |
