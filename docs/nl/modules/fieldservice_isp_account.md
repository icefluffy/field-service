# Facturatie van werkorders

`fieldservice_isp_account` · RSN-module (aangepast of ontwikkeld voor RSN)

[Terug naar de inhoud](../README.md)

Factureert werkorders op basis van uren van werknemers (urenstaten) of kosten van onderaannemers en materiaal (tabblad Boekhouding). Menu: Boekhouding > Klanten > Bewerkingen > Serviceopdrachten.

## Boekhoudkundige status

Concept > **Nakijken vereist** > **Bevestigd** > **Volledig gefactureerd**, of **Niets gefactureerd**.

1. Bij **Voltooien** van de werkorder wordt de status Nakijken vereist. Controle: een onderaannemer (leverancier) moet kostenlijnen hebben, een eigen werknemer urenstaten. Anders kan de werkorder niet voltooid worden.
2. **Bevestigen** (Dispatcher): status Bevestigd. Voor onderaannemers wordt de aankoopfactuur gemaakt.
3. **Factuurconcept aanmaken** (Facturatie-rechten): conceptfactuur met uren, kosten en materiaal, tegen de prijslijst van de klant. Status Volledig gefactureerd.
4. Of **Geen factuur** (Facturatie-rechten): status Niets gefactureerd.

Facturatie per dossier of per klantorder (zie die modules) gebruikt dezelfde voltooide werkorders.

## Rechten

- Bevestigen: Buitendienst / Dispatcher.
- Factuurconcept aanmaken, Geen factuur: Boekhouding / Facturatie (`account.group_account_invoice`).
- Urenstaten: Urenstaten-rechten; een gebruiker met alleen 'eigen urenstaten' ziet alleen zijn eigen regels.

## Technische gegevens

- Technische naam: `fieldservice_isp_account`
- Versie: 18.0.1.1.3
- Hangt af van: `fieldservice_account_analytic`, `fieldservice_project`, `hr_timesheet`
- Menu's:
  - Boekhouding > Klanten > Bewerkingen > Serviceopdrachten

### Toegangsrechten (L = lezen, S = schrijven, A = aanmaken, V = verwijderen)

| Model | Groep | L | S | A | V |
|---|---|---|---|---|---|
| `hr.employee` | Portaalgebruiker | ja | - | - | - |

### Recordregels

- account.analytic.line.timesheet.user: filter `[('user_id', '=', user.id), ('project_id', '!=', False)]`; geldt voor Urenstaten / Gebruiker: alleen eigen urenstaten.
