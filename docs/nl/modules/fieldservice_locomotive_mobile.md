# Mobiele werkorders (telefoon/tablet)

`fieldservice_locomotive_mobile` · RSN-module (aangepast of ontwikkeld voor RSN)

[Terug naar de inhoud](../README.md)

Vereenvoudigde weergave van de werkorder op telefoon en tablet voor leden van een ingesteld team (bij RSN: Locomotive). In plaats van tabbladen komt één doorlopende pagina met:

- Wielstellen (knop Wielstel invoeren),
- Instructies,
- Planning (alleen ETA),
- Activiteiten (naam, hoeveelheid, Voltooien en regel toevoegen),
- Uitvoering met de knoppen **Start** (groen) en **Stop** (rood),
- het blok Vrijgave wagon,
- het blok voorraad/materiaal (voorraadaanvragen): product en hoeveelheid, daaronder **Status aanvraag** en de knop **Indienen** (alleen zichtbaar als er een aanvraag in Concept is).

Klantreferentie, sjabloon, team, voertuig, dossier, tags, motief codes en de afdrukknoppen zijn op de telefoon verborgen (niet verwijderd). Correcties gebeuren in de gewone, volledige weergave.

## Workflow

1. **Start**: bewaart het starttijdstip (servertijd) en zet de werkorder in de status 'Status bij start' van het team; leeg = de status met de naam 'In uitvoering'. Bestaat die niet, dan volgt een fout en wordt niets bewaard.
2. Werk uitvoeren, activiteiten voltooien, materiaal aanvragen en op **Indienen** drukken als de lijst compleet is, formulieren invullen.
3. **Pauze** (oranje, net boven Stop): noteert het begin van de pauze en meldt het in de chatter; de knop wordt dan **Hervatten**. Hervatten telt de pauze op bij 'Pauzetijd (min)' (tabblad Uitvoering). Stop tijdens een pauze sluit de pauze eerst af.
4. **Stop**: bewaart het eindtijdstip en zet de werkorder in de 'Status bij stop' van het team. Leeg of Voltooid: de werkorder wordt normaal voltooid, met alle controles (verplichte activiteiten, urenstaten, inspectielijnen, e-mail bij voltooiing). Lukt een controle niet, dan wordt de stoptijd niet bewaard en kan Stop opnieuw.

Een internetverbinding is nodig. Bestaande tijdstippen worden niet overschreven.

## Instellen (beheerder)

1. Menu **Instellingen mobiele werkorders** (alleen Beheer / Instellingen).
2. Per team en per bedrijf: 'Vereenvoudigde werkorders op telefoon/tablet' aanvinken, eventueel Status bij start en Status bij stop kiezen.
3. Per medewerker: de medewerker moet lid zijn van dat team (`fieldservice_worker_teams`) en dezelfde gekoppelde contactpersoon hebben als zijn login-gebruiker.

## Rechten

- Instellen: Beheer / Instellingen.
- Gebruiken: de gewone rechten van de werkorder blijven gelden (minstens Buitendienst / Gebruiker). Voor het blok Vrijgave wagon: Voorbereider vrijgaveconcept.

## Technische gegevens

- Technische naam: `fieldservice_locomotive_mobile`
- Versie: 18.0.1.4.1
- Hangt af van: `web`, `fieldservice`, `fieldservice_release`
- Menu's:
  - Instellingen mobiele werkorders (alleen voor: Beheer / Instellingen)
