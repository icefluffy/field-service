# Facturen op werkorders

`fieldservice_account` · OCA-module (afhankelijkheid, standaard)

[Terug naar de inhoud](../README.md)

OCA-basis voor facturatie: koppelt facturen aan werkorders (veld en slimme knop op de werkorder, werkorders op de factuurlijn). Basis voor alle RSN-facturatiemodules.

## Technische gegevens

- Technische naam: `fieldservice_account`
- Versie: 18.0.1.1.1
- Hangt af van: `fieldservice`, `account`

### Toegangsrechten (L = lezen, S = schrijven, A = aanmaken, V = verwijderen)

| Model | Groep | L | S | A | V |
|---|---|---|---|---|---|
| `account.move.line` | Buitendienst / Gebruiker | ja | ja | ja | ja |
