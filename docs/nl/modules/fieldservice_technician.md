# Technieker: beperkt menu en werkorders aanmaken

`fieldservice_technician` · RSN-module

[Terug naar de inhoud](../README.md)

Instellingen voor techniekers: ze zien alleen de apps die ze gebruiken, ze kunnen zelf werkorders aanmaken en alleen dispatchers en managers kunnen werkorders verwijderen.

## Wat het doet

- Groep **Technieker (beperkt menu)** (categorie Buitendienst technieker): verbergt de apps Apps, Contacten, CRM, Dossiers (met Klantorders), Inkoop, Link Tracker, Project, Reparaties, Verkoop en Voorraadaanvragen. Agenda, Buitendienst, Chat, Dashboards, Onderhoud, Productie, To-do, Urenstaten, Voorraad en Werknemers blijven zichtbaar.
- Alleen het menu wordt verborgen. De rechten blijven dezelfde: formulieren en knoppen op de werkorder (ingangskeuring, wielstellen, JNS-controle, remtest, materiaal aanvragen) werken zoals voordien.
- Werkorders aanmaken: Buitendienst / Gebruiker (alleen eigen documenten) en hoger mag werkorders aanmaken (Buitendienst > Werkorders > Nieuw). Een gebruiker die geen Dispatcher of Manager is, wordt automatisch als medewerker op de nieuwe werkorder gezet, zodat hij ze daarna ook ziet. Een dossier is niet verplicht.
- Werkorders verwijderen kan alleen nog met Buitendienst / Dispatcher of Manager. Anderen krijgen de melding 'Alleen dispatchers en managers kunnen werkorders verwijderen.'

## Instellen

1. Installeer de module één keer via Apps (eerst 'Lijst met apps bijwerken'). `base_menu_visibility_restriction` wordt mee geïnstalleerd.
2. Geef elke technieker de groep Technieker (beperkt menu): Instellingen > Gebruikers & bedrijven > Gebruikers > gebruiker > tabblad Toegangsrechten, categorie Buitendienst technieker.
3. Geef techniekers geen **Beheer / Instellingen**. Met die groep zien ze Instellingen en alle beheerdersmenu's, en ze kunnen zichzelf de rechten teruggeven.
4. De gebruiker moet de pagina herladen (of opnieuw inloggen) om het nieuwe menu te zien.

Een app die later geïnstalleerd wordt (bv. CRM), is pas verborgen nadat deze module opnieuw bijgewerkt is met `fsmupdate.sh`. Wie een ander menu wil verbergen, zet de groep in het veld Uitgesloten groepen van dat menu (ontwikkelaarsmodus: Instellingen > Technisch > Menu-items).

## Technische gegevens

- Technische naam: `fieldservice_technician`
- Versie: 18.0.1.0.0
- Hangt af van: `fieldservice`, `base_menu_visibility_restriction`
- Nieuwe gebruikersgroepen:
  - Technieker (beperkt menu) (`fieldservice_technician.group_fsm_technician`)
- Verborgen menu's (Uitgesloten groepen = Technieker (beperkt menu)): `base.menu_management`, `contacts.menu_contacts`, `crm.crm_menu_root`, `fieldservice_dossier.menu_fsm_dossier_root`, `purchase.menu_purchase_root`, `utm.menu_link_tracker_root`, `project.menu_main_pm`, `repair.menu_repair_order`, `sale.sale_menu_root`, `stock_request.menu_stock_request_root`. Menu's van modules die niet geïnstalleerd zijn, worden overgeslagen.

### Toegangsrechten (L = lezen, S = schrijven, A = aanmaken, V = verwijderen)

| Model | Groep | L | S | A | V |
|---|---|---|---|---|---|
| `fsm.order` | Buitendienst / Gebruiker (alleen eigen documenten) | ja | ja | ja | - |

Verwijderen wordt daarnaast in de code geweigerd voor iedereen die geen Dispatcher of Manager is, ook als een andere module (bv. `fieldservice_sale_order_create_wizard`) verwijderrechten geeft.
