# Rollen en rechten

Deze pagina geeft eerst per rol welke groepen nodig zijn, daarna welke groepen elke module gebruikt. De groepen stel je in via Instellingen > Gebruikers & bedrijven > Gebruikers > gebruiker > tabblad Toegangsrechten (sommige extra groepen zie je alleen in de ontwikkelaarsmodus).

## Basisregels die voor iedereen gelden

- **Bedrijven**: dossiers, klantorders, ingangskeuringen, wielstelformulieren, JNS-controles, remtesten en vrijgaves zijn per bedrijf afgeschermd. Een gebruiker moet het bedrijf van de wagon/werkorder bij zijn toegestane bedrijven hebben en het ook actief geselecteerd hebben (bedrijfskiezer rechtsboven). Anders krijgt hij een toegangsfout, ook op de telefoon.
- **Medewerker koppelen**: elke technieker heeft een buitendienstmedewerker (Buitendienst > Stamgegevens > Medewerkers) en een werknemer (Werknemers). De contactpersoon van de medewerker moet dezelfde zijn als die van zijn login-gebruiker, en de werknemer moet aan de gebruiker gekoppeld zijn in het bedrijf van de werkorder. Zonder die koppelingen werken de telefoonweergave, de activiteiten (urenregel) en de vrijgave niet.
- **Onderhoud**: elke wagon is ook apparatuur in de app Onderhoud. Sinds `fieldservice_maintenance` 18.0.1.0.6 hoeft een technieker de wagon niet meer te volgen; Buitendienst / Gebruiker volstaat. Op een oudere versie geeft elke wagon die hij niet volgt een toegangsfout.
- **Bedrijfswissel en herladen**: als een technieker een record van een ander bedrijf opent, schakelde Odoo vroeger automatisch van bedrijf en herlaadde de pagina, soms zonder einde (een 'herlaadlus' bij het openen van een dossier of werkorder). Sinds `fieldservice_release` 18.0.1.1.23 gebeurt dat niet meer; hij krijgt dan een gewone toegangsfout.
- **Teams**: de technieker moet lid zijn van zijn team (Teamleden). Voor de telefoonweergave moet dat team 'Vereenvoudigde werkorders op telefoon/tablet' aan hebben.
- **'Alleen eigen documenten'** filtert in deze fork niet op eigen werkorders, alleen op bedrijf. De beperking tot toegewezen werkorders komt van de groep Voorbereider vrijgaveconcept.

## Groepen in de buitendienst

| Groep | Bevat | Gebruik |
|---|---|---|
| Buitendienst / Gebruiker (alleen eigen documenten) | Interne gebruiker | minimum voor het menu Buitendienst; werkorders lezen, wijzigen en aanmaken (met `fieldservice_technician`), wagons en wielstellen lezen/wijzigen/aanmaken |
| Buitendienst / Gebruiker | vorige + Voertuigen beheren | dossiers, klantorders, formulieren, menu Dossiers |
| Buitendienst / Dispatcher | Gebruiker | werkorders verwijderen, Rapportering, boekhoudkundig Bevestigen, vrijgave afronden, voorraadaanvragen beheren |
| Buitendienst / Manager | Dispatcher | Configuratie (buitendienst en dossiers), alle keuzelijsten, verwijderen |
| Dossiergoedkeurder | Buitendienst / Gebruiker | dossiers goedkeuren en afwijzen |
| Remtest-validator | Buitendienst / Gebruiker | remtesten valideren, afwijzen en corrigeren (niet de eigen test) |
| Technieker (beperkt menu) | - | verbergt de apps die een technieker niet gebruikt (Apps, Contacten, CRM, Dossiers, Inkoop, Link Tracker, Project, Reparaties, Verkoop, Voorraadaanvragen); rechten blijven dezelfde |
| Voorbereider vrijgaveconcept | Interne gebruiker | vrijgaveconcept voorbereiden en tekenen als technieker; ziet dan alleen eigen toegewezen werkorders |
| Buitendienstapparatuur beheren | - | menu's Apparatuur (wagons) |
| Buitendienstteams beheren, Buitendiensttags beheren, Categorieën Buitendienstmedewerkers beheren, Gebieden beheren | - | beheer van teams, tags, categorieën, gebieden |
| Sjablonen Buitendienstwerkorders beheren | - | sjablonen; standaard voor alle interne gebruikers (via `fieldservice_sale`) |

Groepen buiten de buitendienst die het proces nodig heeft:

| Groep | Waarvoor |
|---|---|
| Boekhouding / Facturatie | Factuurconcept aanmaken, Geen factuur, facturen van dossier en klantorder |
| Verkoop / Gebruiker: alleen eigen documenten (of hoger) | Nieuwe offerte op klantorder of dossier |
| Urenstaten / Gebruiker (eigen urenstaten of hoger) | urenregels op werkorders (voorwaarde om te kunnen voltooien als werknemer) |
| Voorraad / Gebruiker | leveringen valideren (magazijn) |
| Stock Request User (categorie Voorraadaanvraag) | zelf materiaal aanvragen op een werkorder |
| Beheer / Instellingen | Motief codes beheren, Instellingen mobiele werkorders |

## Rollen

### Technieker (telefoon of tablet)

- Buitendienst / Gebruiker
- Technieker (beperkt menu) (categorie Buitendienst technieker): toont alleen Agenda, Buitendienst, Chat, Dashboards, Onderhoud, Productie, To-do, Urenstaten, Voorraad en Werknemers
- Voorbereider vrijgaveconcept (als hij het vrijgaveconcept invult en tekent; hij ziet dan alleen werkorders waarop hij staat)
- Urenstaten / Gebruiker: alleen eigen urenstaten
- Stock Request User en Voorraad / Gebruiker (als hij zelf materiaal aanvraagt en indient; zonder Voorraad / Gebruiker krijgt hij een toegangsfout bij het openen van een werkorder)
- Koppelingen: medewerker en werknemer gekoppeld aan zijn gebruiker, lid van zijn team, bedrijf van de wagons toegestaan.
- Niet: Beheer / Instellingen. Een technieker met beheerdersrechten ziet Instellingen en kan zijn eigen rechten wijzigen.

Kan: werkorder aanmaken (hij wordt er zelf medewerker op), wagons aanmaken, werkorder starten en stoppen, activiteiten voltooien, ingangskeuring, opname wielstellen, JNS-controle en remtest invullen en voltooien, materiaal aanvragen en de aanvraag indienen, vrijgaveconcept invullen en tekenen.

### Remtest-validator

- Remtest-validator (bevat Buitendienst / Gebruiker). Valideert alleen remtesten die hij niet zelf uitvoerde.

### Werkvoorbereider / dispatcher (planning, coördinator)

- Buitendienst / Dispatcher
- Buitendienstapparatuur beheren (wagons beheren)
- Urenstaten (alle urenstaten nakijken: Urenstaten / Gebruiker: alle urenstaten of hoger)
- Verkoop / Gebruiker: alleen eigen documenten (offertes)
- Voorraad / Gebruiker (als hij leveringen valideert)

Kan: klantorders en dossiers aanmaken, wagons toevoegen, werkorders aanmaken en plannen, vrijgaveformulier aanmaken, als verantwoordelijke tekenen en Vrijgeven voor gebruik, werkorders boekhoudkundig Bevestigen. De groep Voorbereider vrijgaveconcept is voor hem niet nodig (als Dispatcher geldt de beperking tot eigen werkorders niet).

### Dossiergoedkeurder (kwaliteit)

- Dossiergoedkeurder (bevat Buitendienst / Gebruiker). Keurt dossiers goed of af na 'Goedkeuring aanvragen'.

### Boekhouding

- Boekhouding / Facturatie
- Buitendienst / Gebruiker (dossiers en klantorders openen; Dispatcher als hij ook moet Bevestigen)

Kan: factuurconcept per werkorder, per dossier of per klantorder, Geen factuur.

### Magazijn

- Voorraad / Gebruiker
- Voorraadaanvraag / Beheerder voorraadaanvragen (met alleen Gebruiker voorraadaanvragen ziet hij enkel zijn eigen aanvragen, niet die van de techniekers)
- Buitendienst / Gebruiker (alleen eigen documenten) (zonder deze groep mislukt Bevestigen met een toegangsfout op de buitendienstlocatie)

Kan: aanvragen indienen en bevestigen, leveringen en retours bevestigen. Krijgt een to-do en melding per aangevraagd product als hij bij het magazijn als **Magazijnier** staat ([Meldingen voor voorraadaanvragen](modules/fieldservice_stock_request_notify.md)). Zie [Handleiding magazijn](handleiding-magazijn.md).

### Beheerder

- Buitendienst / Manager, alle extra buitendienstgroepen
- Beheer / Instellingen (Motief codes, Instellingen mobiele werkorders, gebruikers en groepen)

Beheert: statussen, teams, sjablonen, inspectietypes, revisiewerkplaatsen, JNS- en remtestkeuzelijsten, afdruklay-outs.

## Matrix: rol x actie

| Actie | Technieker | Validator | Dispatcher | Kwaliteit | Boekhouding | Beheerder |
|---|---|---|---|---|---|---|
| Klantorder / dossier aanmaken | ja (geen menu met Technieker (beperkt menu)) | ja | ja | ja | ja | ja |
| Werkorder aanmaken | ja | ja | ja | ja | - | ja |
| Werkorder verwijderen | - | - | ja | - | - | ja |
| Werkorder Start / Stop, activiteiten | ja | ja | ja | ja | - | ja |
| Formulieren invullen en voltooien | ja | ja | ja | ja | - | ja |
| Remtest valideren | - | ja | - | - | - | - |
| Dossier goedkeuren | - | - | - | ja | - | - |
| Vrijgaveconcept, tekenen technieker | ja (met groep) | - | ja | - | - | ja |
| Vrijgeven voor gebruik | - | - | ja | - | - | ja |
| Boekhoudkundig Bevestigen | - | - | ja | - | (met Dispatcher) | ja |
| Factuurconcept / Geen factuur | - | - | - | - | ja | (met Facturatie) |
| Nieuwe offerte | - | - | ja (met Verkoop) | - | - | (met Verkoop) |
| Keuzelijsten en configuratie | lezen | lezen | lezen | lezen | lezen | ja |

"Kwaliteit" is de Dossiergoedkeurder. "ja" bij Kwaliteit en Validator voor de gewone acties volgt uit Buitendienst / Gebruiker, dat in die groepen zit. Of iemand een actie in de praktijk doet, is een afspraak binnen RSN.

## Groepen per module

- **[Buitendienst (basis)](modules/fieldservice.md)**: nieuwe groep(en): Buitendienst / Gebruiker (alleen eigen documenten), Buitendienst / Gebruiker, Buitendienst / Dispatcher, Buitendienst / Manager, Buitendienstteams beheren, Categorieën Buitendienstmedewerkers beheren, Buitendiensttags beheren, Buitendienstapparatuur beheren, Sjablonen Buitendienstwerkorders beheren, Gebieden beheren
- **[Gebieden](modules/base_territory.md)**: gebruikt Interne gebruiker
- **[Mobiele werkorders (telefoon/tablet)](modules/fieldservice_locomotive_mobile.md)**: gebruikt Beheer / Instellingen
- **[Wagons als onderhoudsapparatuur](modules/fieldservice_maintenance.md)**: gebruikt Buitendienst / Gebruiker (alleen eigen documenten): alle onderhoudsapparatuur lezen, wijzigen en aanmaken
- **[Uitrustingstypes](modules/fieldservice_equipment_type.md)**: gebruikt Buitendienst / Gebruiker (alleen eigen documenten), Buitendienst / Manager, Buitendienstapparatuur beheren
- **[Motief codes (schadecodes)](modules/fieldservice_damage_codes.md)**: gebruikt Beheer / Instellingen, Buitendienst / Gebruiker
- **[Houdercodes](modules/fieldservice_keeper_code.md)**: gebruikt Buitendienst / Gebruiker, Buitendienst / Manager
- **[Revisiekader](modules/fieldservice_revision_frame.md)**: gebruikt Buitendienst / Gebruiker, Buitendienst / Manager
- **[Dossiers](modules/fieldservice_dossier.md)**: gebruikt Buitendienst / Gebruiker, Buitendienst / Manager; nieuwe groep(en): Dossiergoedkeurder
- **[Klantorders](modules/fieldservice_client_order.md)**: gebruikt Buitendienst / Gebruiker, Buitendienst / Manager
- **[Ingangskeuring wagon](modules/fieldservice_dossier_wagon_intake.md)**: gebruikt Buitendienst / Gebruiker
- **[Opname wielstellen](modules/fieldservice_wheelset_report.md)**: gebruikt Buitendienst / Gebruiker, Buitendienst / Manager
- **[JNS-controle](modules/fieldservice_jns_check.md)**: gebruikt Buitendienst / Gebruiker, Buitendienst / Manager
- **[Remtest](modules/fieldservice_brake_test.md)**: gebruikt Buitendienst / Gebruiker, Buitendienst / Manager; nieuwe groep(en): Remtest-validator
- **[Activiteiten](modules/fieldservice_activity.md)**: gebruikt Buitendienst / Gebruiker, Buitendienst / Manager
- **[Voorraadaanvragen op werkorders](modules/fieldservice_stock_request.md)**: gebruikt Buitendienst / Dispatcher, Buitendienst / Gebruiker, Interne gebruiker
- **[Meldingen voor voorraadaanvragen](modules/fieldservice_stock_request_notify.md)**: geen eigen groepen; Magazijniers invullen vraagt Voorraad / Beheerder
- **[Voertuigen](modules/fieldservice_vehicle.md)**: gebruikt Buitendienst / Gebruiker, Buitendienst / Manager; nieuwe groep(en): Voertuigen beheren
- **[Voorraad in voertuigen](modules/fieldservice_vehicle_stock.md)**: gebruikt Buitendienst / Gebruiker
- **[Routes en dagroutes](modules/fieldservice_route.md)**: gebruikt Buitendienst / Dispatcher, Buitendienst / Gebruiker, Buitendienst / Manager
- **[Groottes](modules/fieldservice_size.md)**: gebruikt Buitendienst / Dispatcher, Buitendienst / Gebruiker, Buitendienst / Manager
- **[Vrijgave voor gebruik](modules/fieldservice_release.md)**: gebruikt Buitendienst / Dispatcher, Buitendienst / Manager; nieuwe groep(en): Voorbereider vrijgaveconcept
- **[Facturen op werkorders](modules/fieldservice_account.md)**: gebruikt Buitendienst / Gebruiker
- **[Analytische rekeningen en factuuradres](modules/fieldservice_account_analytic.md)**: gebruikt Buitendienst / Dispatcher, Buitendienst / Manager
- **[Verkoop van buitendienst](modules/fieldservice_sale.md)**: gebruikt Buitendienst / Gebruiker
- **[Verkooporder vanuit buitendienst](modules/fieldservice_sale_order_create_wizard.md)**: gebruikt Buitendienst / Gebruiker (alleen eigen documenten)
- **[CRM-koppeling](modules/fieldservice_crm.md)**: gebruikt Buitendienst / Gebruiker, Interne gebruiker
- **[Project-koppeling](modules/fieldservice_project.md)**: gebruikt Interne gebruiker
- **[Technieker: beperkt menu en werkorders aanmaken](modules/fieldservice_technician.md)**: gebruikt Buitendienst / Gebruiker (alleen eigen documenten), Buitendienst / Dispatcher, Buitendienst / Manager; nieuwe groep(en): Technieker (beperkt menu)
- **[Menu's verbergen per groep](modules/base_menu_visibility_restriction.md)**: veld Uitgesloten groepen op menu's; geen eigen groep

De exacte rechten per model (lezen, schrijven, aanmaken, verwijderen) en de recordregels staan onderaan elke modulepagina.
