# Workflows

Het volledige proces van een klantaanvraag tot de factuur. Elke stap verwijst naar de module die ze uitvoert.

## 1. Aanvraag en offerte

1. **Klantorder aanmaken** (Dossiers > Klantorders): klant, klantreferentie, contact, team, coördinator, vraag van de klant. [Klantorders](modules/fieldservice_client_order.md)
2. **Wagons toevoegen** > Dossiers aanmaken: één dossier per wagon, met de standaard inspectielijnen.
3. Eventueel **Nieuwe offerte** (een offerte voor alle wagons, of per dossier). Offertes worden niet vanuit Verkoop gefactureerd. [Offertes](modules/fieldservice_client_order_sale.md)

Wie: dispatcher / werkvoorbereider (Buitendienst / Gebruiker; voor offertes ook Verkoop).

## 2. Dossier plannen

1. Dossier openen, inspectielijnen controleren (bv. Ingangskeuring, Opname Wielstellen; JNS-controle en Remtest toevoegen als nodig).
2. Per lijn een **werkorder koppelen** (+): een bestaande of een nieuwe. Werkorders aanmaken kan met Buitendienst / Gebruiker (`fieldservice_technician`); verwijderen alleen met Dispatcher of Manager.
3. **Plannen**: dossier Gepland. [Dossiers](modules/fieldservice_dossier.md)

## 3. Werkorder uitvoeren (technieker)

```
Gepland --Start--> In uitvoering
In uitvoering: werk, formulieren, materiaal
In uitvoering --Stop--> Voltooid
```

Een technieker kan ook zelf een werkorder aanmaken (Buitendienst > Werkorders > Nieuw, locatie kiezen). Hij wordt er automatisch medewerker op; een dossier is niet verplicht. [Technieker](modules/fieldservice_technician.md)

1. Technieker opent de werkorder op telefoon of tablet (vereenvoudigde weergave voor zijn team). [Mobiele werkorders](modules/fieldservice_locomotive_mobile.md)
2. **Start**: starttijd en status 'Status bij start' (standaard In uitvoering). Het dossier en de klantorder gaan automatisch naar In uitvoering.
3. **Formulieren** via de grote knoppen bovenaan (oranje = open, groen = klaar):
   - Ingangskeuring: invullen, Keuring voltooien. [Ingangskeuring](modules/fieldservice_dossier_wagon_intake.md)
   - Opname wielstellen: Wielstellen invoeren, Voltooien; waarden gaan naar de wagon. [Opname wielstellen](modules/fieldservice_wheelset_report.md)
   - JNS-controle: invullen, Afronden. [JNS-controle](modules/fieldservice_jns_check.md)
   - Remtest: invullen, Voltooien, daarna validatie. [Remtest](modules/fieldservice_brake_test.md)
4. **Activiteiten** voltooien; factureerbare activiteiten maken een urenregel. [Activiteiten](modules/fieldservice_activity.md)
5. **Materiaal** aanvragen, magazijn levert. [Voorraadaanvragen](modules/fieldservice_stock_request.md), [Handleiding magazijn](handleiding-magazijn.md)
6. **Vrijgaveconcept** invullen en tekenen als technieker (met de groep Voorbereider vrijgaveconcept). [Vrijgave](modules/fieldservice_release.md)
7. **Stop**: eindtijd, werkorder Voltooid. Controles: verplichte activiteiten klaar, urenstaten (eigen werknemer) of kosten (onderaannemer) aanwezig. Geleverde materialen worden naar het tabblad Boekhouding overgenomen; de boekhoudkundige status wordt Nakijken vereist. In de RSN-database stuurt een serveractie bij voltooiing een e-mail naar de coördinator van het dossier.

## 4. Controle, goedkeuring en vrijgave

```
Dossier:
  In uitvoering --Goedkeuring aanvragen--> Wacht op goedkeuring
  Wacht op goedkeuring --Goedkeuren--> Goedgekeurd --Afsluiten--> Afgesloten
  Wacht op goedkeuring --Afwijzen (met notitie)--> terug
Remtest:
  Voltooien --> Te valideren --Valideren / Afwijzen--> Gevalideerd
Vrijgave:
  Concept --tekenen technieker en verantwoordelijke--> Vrijgeven voor gebruik
  --> Vrijgegeven
```

1. Remtest-validator valideert de remtest (niet de eigen). Pas dan is de dossierlijn klaar.
2. Dispatcher controleert het vrijgaveformulier, tekent als verantwoordelijke en klikt **Vrijgeven voor gebruik**. Daarna niet meer terug te zetten.
3. Werkvoorbereider klikt **Goedkeuring aanvragen** op het dossier (alle verplichte lijnen klaar).
4. Dossiergoedkeurder klikt **Goedkeuren** of **Afwijzen** (met notitie). Wijzigt een resultaat later, dan moet opnieuw goedgekeurd worden.

## 5. Rapporten

- **Rapport** (PDF) en **Bewerkbaar rapport** (Word) op de werkorder, zodra ze Voltooid is. [Werkbon en rapport](modules/fieldservice_print_workorder.md)
- Afdrukken van ingangskeuring, opname wielstellen, JNS-controle (RSN- of klantlay-out), remtest, vrijgave en Instandsetzungsbericht.

## 6. Facturatie

```
Werkorder Voltooid --> Nakijken vereist --Bevestigen--> Bevestigd
Bevestigd --Factuurconcept aanmaken--> Volledig gefactureerd
Bevestigd --Geen factuur--> Niets gefactureerd
```

Drie manieren, op dezelfde voltooide werkorders:

1. Per werkorder: **Bevestigen** (Dispatcher), dan **Factuurconcept aanmaken** of **Geen factuur** (Boekhouding / Facturatie). [Facturatie](modules/fieldservice_isp_account.md)
2. Per dossier: **Factuur aanmaken** / **Eén factuur aanmaken**.
3. Per klantorder: **Factuur aanmaken** > **Conceptfactuur aanmaken**: één factuur met een sectie per dossier en de klantreferentie.

De wagonnummers komen automatisch op de factuurlijnen. [Wagonnummers op de factuur](modules/fieldservice_add_wagon_to_invoice.md)

## 7. Afsluiten

Dossier **Afsluiten** (vraagt Goedgekeurd als de goedkeuringslijn verplicht is), daarna klantorder **Afsluiten**.

## Wie doet wat (samenvatting)

| Stap | Rol | Nodige groep |
|---|---|---|
| Klantorder, dossiers, offerte | Werkvoorbereider | Buitendienst / Gebruiker (+ Verkoop) |
| Werkorders aanmaken | Dispatcher of technieker | Buitendienst / Gebruiker |
| Werkorders plannen en verwijderen | Dispatcher | Buitendienst / Dispatcher |
| Start/Stop, formulieren, activiteiten | Technieker | Buitendienst / Gebruiker, Urenstaten |
| Materiaal aanvragen | Technieker | Gebruiker voorraadaanvragen, Voorraad / Gebruiker |
| Indienen | Technieker (of dispatcher of magazijnier) | Gebruiker voorraadaanvragen (eigen aanvragen), Dispatcher of Beheerder voorraadaanvragen |
| Bevestigen en leveren | Magazijn | Voorraad / Gebruiker, Beheerder voorraadaanvragen, Buitendienst / Gebruiker (alleen eigen documenten) |
| Vrijgaveconcept | Technieker | Voorbereider vrijgaveconcept |
| Remtest valideren | Validator | Remtest-validator |
| Vrijgeven voor gebruik | Dispatcher | Buitendienst / Dispatcher |
| Dossier goedkeuren | Kwaliteit | Dossiergoedkeurder |
| Bevestigen | Dispatcher | Buitendienst / Dispatcher |
| Factureren | Boekhouding | Boekhouding / Facturatie |
