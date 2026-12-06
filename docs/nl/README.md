# Documentatie Buitendienst RSN (Odoo 18)

Deze documentatie beschrijft de buitendienst (Field Service) zoals RSN ze gebruikt: de eigen RSN-modules volledig, de OCA-modules waarvan ze afhangen, de workflows van aanvraag tot factuur en de rechten die elke gebruiker nodig heeft.

Bron: de code in icefluffy/field-service, branch 18.0 (stand 5 december 2026, commit 0c65c9d2). Menunamen, knoppen en statussen staan zoals in de Nederlandse vertaling van Odoo. Wat alleen in de RSN-database is ingesteld (eigen statussen, serveracties, e-mailsjablonen, de echte gebruikers) staat niet in de code en is hier dus niet nagekeken.

## Inhoud

1. [Workflows](workflows.md): het volledige proces van klantaanvraag tot factuur.
2. [Rollen en rechten](rollen-en-rechten.md): welke groepen elke rol nodig heeft, per module.
3. [Handleiding magazijn](handleiding-magazijn.md): materiaal voor werkorders aanvragen, leveren en terugnemen; ook voor dispatchers en managers. Afdrukbare versie: RSN-Handleiding-Magazijn.docx.
4. Modules, per onderdeel:
   - Basis en algemene werking: [Buitendienst (basis)](modules/fieldservice.md), [Gebieden](modules/base_territory.md), [Medewerkers in meerdere teams](modules/fieldservice_worker_teams.md), [Navigeren](modules/fieldservice_navigate.md), [Mobiele werkorders (telefoon/tablet)](modules/fieldservice_locomotive_mobile.md), [Keuzelijsten met één klik](modules/web_list_dropdown_one_click.md), [Technieker: beperkt menu en werkorders aanmaken](modules/fieldservice_technician.md), [Menu's verbergen per groep](modules/base_menu_visibility_restriction.md)
   - Wagons en wagongegevens: [Wagons als apparatuur en serienummer](modules/fieldservice_equipment_stock.md), [Wagons als onderhoudsapparatuur](modules/fieldservice_maintenance.md), [Uitrustingstypes](modules/fieldservice_equipment_type.md), [Wielstellen op de wagon](modules/fieldservice_vtg_wheelsets.md), [Motief codes (schadecodes)](modules/fieldservice_damage_codes.md), [Houdercodes](modules/fieldservice_keeper_code.md), [Revisiekader](modules/fieldservice_revision_frame.md)
   - Dossiers en klantorders: [Dossiers](modules/fieldservice_dossier.md), [Klantorders](modules/fieldservice_client_order.md), [Offertes per klantorder](modules/fieldservice_client_order_sale.md)
   - Keuringsformulieren: [Ingangskeuring wagon](modules/fieldservice_dossier_wagon_intake.md), [Ingangskeuring afdrukken](modules/fieldservice_dossier_wagon_intake_report.md), [Opname wielstellen](modules/fieldservice_wheelset_report.md), [JNS-controle](modules/fieldservice_jns_check.md), [Remtest](modules/fieldservice_brake_test.md)
   - Uitvoering, activiteiten en voorraad: [Statusflow werkorder](modules/fieldservice_isp_flow.md), [Activiteiten](modules/fieldservice_activity.md), [Voorraad op werkorders](modules/fieldservice_stock.md), [Voorraadaanvragen op werkorders](modules/fieldservice_stock_request.md), [Meldingen voor voorraadaanvragen](modules/fieldservice_stock_request_notify.md), [Voertuigen](modules/fieldservice_vehicle.md), [Voorraad in voertuigen](modules/fieldservice_vehicle_stock.md), [Routes en dagroutes](modules/fieldservice_route.md), [Groottes](modules/fieldservice_size.md)
   - Vrijgave en rapporten: [Vrijgave voor gebruik](modules/fieldservice_release.md), [Werkbon en rapport afdrukken](modules/fieldservice_print_workorder.md), [Instandsetzungsbericht](modules/rsn_repair_report.md)
   - Facturatie: [Geleverde materialen naar boekhouding](modules/fieldservice_stock_account.md), [Facturen op werkorders](modules/fieldservice_account.md), [Analytische rekeningen en factuuradres](modules/fieldservice_account_analytic.md), [Facturatie van werkorders](modules/fieldservice_isp_account.md), [Wagonnummers op de factuur](modules/fieldservice_add_wagon_to_invoice.md)
   - Verkoop, CRM en project: [Verkoop van buitendienst](modules/fieldservice_sale.md), [Verkoop met voorraad](modules/fieldservice_sale_stock.md), [Verkoop, voorraad en routes](modules/fieldservice_sale_stock_route.md), [Verkooporder vanuit buitendienst](modules/fieldservice_sale_order_create_wizard.md), [CRM-koppeling](modules/fieldservice_crm.md), [Project-koppeling](modules/fieldservice_project.md)
5. [Bijlage: niet gebruikte modules](bijlage-niet-gebruikte-modules.md)

## Overzicht

| Onderdeel | Modules |
|---|---|
| Klantorder (CO/...) met offertes | `fieldservice_client_order`, `fieldservice_client_order_sale` |
| Dossier per wagon met inspectielijnen en goedkeuring | `fieldservice_dossier` |
| Keuringsformulieren op de inspectielijnen | Ingangskeuring, Opname wielstellen, JNS-controle, Remtest |
| Werkorder per lijn (telefoon, activiteiten, materiaal) | `fieldservice` + uitvoeringsmodules |
| Vrijgave voor gebruik | `fieldservice_release` |
| Factuur | `fieldservice_isp_account`, `fieldservice_stock_account`, `fieldservice_add_wagon_to_invoice` |
| Wagon = apparatuur + serienummer | `fieldservice_equipment_stock` (+ wielstellen, revisiekader, houdercode) |

## Installeren en bijwerken

De modules worden op de RSN-server uitgerold met `fsmupdate.sh` (bijwerken voor nieuwe velden, weergaven of vertalingen; herstart voor alleen Python). Nieuwe modules worden één keer geïnstalleerd via Apps (eerst 'Lijst met apps bijwerken'). Na wijzigingen in JavaScript moet de pagina op telefoons herladen worden.
