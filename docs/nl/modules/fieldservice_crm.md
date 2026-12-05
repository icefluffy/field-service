# CRM-koppeling

`fieldservice_crm` · OCA-module (afhankelijkheid, standaard)

[Terug naar de inhoud](../README.md)

OCA-module: werkorders aanmaken vanuit een verkoopkans (CRM) en de werkorders tonen op de kans. Afhankelijkheid van `fieldservice_release`.

## Technische gegevens

- Technische naam: `fieldservice_crm`
- Versie: 18.0.1.0.2
- Hangt af van: `fieldservice`, `crm`

### Toegangsrechten (L = lezen, S = schrijven, A = aanmaken, V = verwijderen)

| Model | Groep | L | S | A | V |
|---|---|---|---|---|---|
| `fsm.order` | Interne gebruiker | ja | - | - | - |
| `crm.lead` | Buitendienst / Gebruiker | ja | - | - | - |
