# Meldingen voor voorraadaanvragen

`fieldservice_stock_request_notify` · RSN-module (aangepast of ontwikkeld voor RSN)

[Terug naar de inhoud](../README.md)

Laat het magazijn en de verantwoordelijken meteen weten dat een technieker materiaal aanvraagt op een werkorder. Werkt samen met [Voorraadaanvragen op werkorders](fieldservice_stock_request.md).

## Wat er gebeurt

**Wanneer**: telkens als er materiaal wordt toegevoegd op een werkorder (tabblad Voorraad of het voorraadblok op de telefoon). Eén product is één melding: voegt de technieker 3 producten toe, dan komen er 3 korte berichten. Bij **Indienen** komt er geen nieuwe melding.

Per toegevoegd product:

1. **Kanaal Magazijn** (Discuss): één kanaal voor alle magazijnen. Bericht "Materiaal aangevraagd: 2 (eenheid) × [RB01] Remblok", met links naar de werkorder, de locatie, het dossier, de klantorder, wie het vroeg en de aanvraag (SRO). Een retour heet "Retour van materiaal aangemeld".
2. **To-do "Materiaal klaarzetten: FO031"** voor elke magazijnier van dat magazijn, met als vervaldatum de verwachte datum van de aanvraag. Eén to-do per persoon per aanvraagorder: het tweede en derde product maken geen extra to-do.
3. **Melding en e-mail** "Materiaal aangevraagd: FO031" naar de magazijniers van dat magazijn, de **Coördinator** (verantwoordelijke) van het dossier van de werkorder als er een dossier is, en de **Coördinator** van de klantorder van dat dossier als er een klantorder is.

Wie zelf het materiaal toevoegt, krijgt geen melding. Iedereen krijgt een e-mail met de knop **Openen in Odoo**. Wie in zijn voorkeuren **Notificatie: In Odoo** heeft, ziet het bericht daarnaast in zijn inbox (Discuss-icoon rechtsboven) en als pushmelding op telefoon of pc als hij die toestaat.

**Daarna**:

- De to-do's sluiten vanzelf als de aanvraag **Klaar** of **Geannuleerd** is, of als alle lijnen verwijderd zijn.
- Als een levering of retour bevestigd is, komt er een notitie op de werkorder: "Materiaal geleverd: WH/OUT/..." of "Materiaal terug in het magazijn: WH/IN/...", met de geleverde producten.

## Instellen

1. **Apps** > Apps-lijst bijwerken > `fieldservice_stock_request_notify` installeren (eenmalig). Het kanaal Magazijn en het activiteitstype Materiaal klaarzetten worden mee aangemaakt.
2. **Voorraad > Configuratie > Magazijnen**, magazijn openen, veld **Magazijniers**: de gebruikers die de aanvragen van dat magazijn behandelen. Zij worden automatisch lid van het kanaal Magazijn. Dit veld aanpassen vraagt Voorraad / Beheerder.
3. Dispatchers of anderen die alle aanvragen willen meevolgen, treden zelf toe tot het kanaal: **Discuss** > Kanalen > Magazijn > Deelnemen.
4. Elke gebruiker kiest in **Mijn profiel > Voorkeuren > Notificatie**: **Per e-mail** (alleen e-mail) of **In Odoo** (inbox, plus de e-mail van deze module). Op de telefoon vraagt Odoo **Meldingen inschakelen**: toestaan voor pushmeldingen.
5. Verantwoordelijke op dossier en klantorder: het veld **Coördinator** van het dossier en van de klantorder (standaard wie het aanmaakte). Is het leeg, dan gaat er niets naar die rol.

## Aandachtspunten

- E-mail vraagt een werkende uitgaande mailserver in Odoo (Instellingen > Technisch > Uitgaande mailservers).
- Pushmeldingen in de browser of op de telefoon werken alleen via HTTPS en als de gebruiker ze toestaat; niet getest in de proef.
- Aanvragen die niet aan een werkorder hangen (rechtstreeks in Voorraad aangemaakt) geven geen melding.

## Technische gegevens

- Technische naam: `fieldservice_stock_request_notify`
- Versie: 18.0.1.0.0
- Hangt af van: `mail`, `fieldservice_stock_request`, `fieldservice_client_order`
- Nieuw veld: Magazijn (`stock.warehouse`) > Magazijniers (`fsm_notify_user_ids`)
- Gegevens: kanaal Magazijn, activiteitstype Materiaal klaarzetten (op Voorraadaanvraagorder)
- Geen eigen toegangsrechten of menu's.
