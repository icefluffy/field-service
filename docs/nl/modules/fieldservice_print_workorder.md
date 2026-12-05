# Werkbon en rapport afdrukken

`fieldservice_print_workorder` · RSN-module (aangepast of ontwikkeld voor RSN)

[Terug naar de inhoud](../README.md)

Afdrukbare werkbon en klantrapport voor de werkorder.

- **Afdrukvoorbeeld Werkbon** en **Werkbon afdrukken**: de werkbon voor de technieker (instructies, wielstellen, activiteiten).
- **Rapport** (PDF) en **Bewerkbaar rapport** (Word-kopie om aan te passen): het klantrapport. Deze knoppen verschijnen pas als de werkorder in de status Voltooid staat (of een status die erna komt), niet bij Geannuleerd.
- Ook de afdrukknoppen van het vrijgaveformulier worden hier op de werkorder getoond.

Op de telefoon (vereenvoudigde weergave) zijn deze knoppen verborgen. Geen eigen rechten: wie de werkorder kan lezen, kan afdrukken.

## Technische gegevens

- Technische naam: `fieldservice_print_workorder`
- Versie: 18.0.1.1.1
- Hangt af van: `fieldservice`, `fieldservice_vtg_wheelsets`, `fieldservice_account`, `fieldservice_account_analytic`, `fieldservice_activity`, `fieldservice_equipment_stock`
