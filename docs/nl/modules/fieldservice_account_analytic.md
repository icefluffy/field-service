# Analytische rekeningen en factuuradres

`fieldservice_account_analytic` · RSN-module (aangepast of ontwikkeld voor RSN)

[Terug naar de inhoud](../README.md)

Analytische rekeningen op locaties en werkorders, en de keuze aan wie gefactureerd wordt: het contact of de locatie (veld 'Factureren aan'). Instellen: Buitendienst > Stamgegevens > Locaties > analytische rekening.

## Rechten

Analytische regels en rekeningen: Dispatcher lezen, wijzigen, aanmaken; Manager alles.

## Technische gegevens

- Technische naam: `fieldservice_account_analytic`
- Versie: 18.0.1.1.4
- Hangt af van: `fieldservice_account`, `analytic`, `product`

### Toegangsrechten (L = lezen, S = schrijven, A = aanmaken, V = verwijderen)

| Model | Groep | L | S | A | V |
|---|---|---|---|---|---|
| `account.analytic.line` | Buitendienst / Manager | ja | ja | ja | ja |
| `account.analytic.line` | Buitendienst / Dispatcher | ja | ja | ja | - |
| `account.analytic.account` | Buitendienst / Manager | ja | ja | ja | ja |
| `account.analytic.account` | Buitendienst / Dispatcher | ja | ja | ja | - |

### Recordregels

- account.analytic.line.fsm.manager: alle records (heft een beperkende regel op); geldt voor Buitendienst / Manager.
- account.analytic.line.fsm.dispatcher: alle records (heft een beperkende regel op); geldt voor Buitendienst / Dispatcher.
