# Ingangskeuring wagon

`fieldservice_dossier_wagon_intake` · RSN-module (aangepast of ontwikkeld voor RSN)

[Terug naar de inhoud](../README.md)

Digitale ingangskeuring van een binnenkomende wagon, gekoppeld aan de dossierlijn **Ingangskeuring**. Eén keuring per dossierlijn.

## Workflow

1. Op het dossier: lijn Ingangskeuring aan een werkorder koppelen (+). Zonder werkorder vraagt een melding eerst te koppelen.
2. Openen via **Ingangskeuring openen** op de lijn, of op de werkorder via de grote knop bovenaan: oranje **Ingangskeuring invullen** zolang niet voltooid, groen **Ingangskeuring klaar** als ze klaar is (ook op de telefoon).
3. Invullen. Er is geen Startknop: zodra één veld of bevinding is ingevuld en bewaard gaat de keuring van Niet gestart naar In uitvoering (dossierlijn In uitvoering).
   - Wagongegevens, houder en houdercode, revisiekader en -datum (gedeeld met de wagon).
   - **Lastgrensraster** zoals op het plaatje: lijncategorieën (oude letters A-E of EN 15528: A, B1, B2, C2, C3, C4, D2, D3, D4, E4, E5) en één rij per snelheid (geen letter = 80 km/h, S = 100, SS = 120 of een ander getal). Live controles: elke cel ingevuld (0 t telt), 0-200 t, een hogere categorie draagt nooit minder dan de vorige, een snellere rij nooit meer dan de tragere.
   - Per onderdeel: **OK**, **Defect** of **Niet van toepassing**, met eventueel aantal en uitleg.
4. **Keuring voltooien**: controleert dat alles ingevuld is (getallen niet nul, raster correct, elk onderdeel beoordeeld). Ontbreekt iets, dan toont een pop-up wat. Voltooien vergrendelt de keuring en zet de dossierlijn op Voltooid met resultaat Niet van toepassing (een binnenkomende wagon is altijd beschadigd, er is dus geen geslaagd/mislukt).
5. **Heropenen** zet de keuring terug op In uitvoering; een goedgekeurd dossier verliest dan zijn goedkeuring. Afgesloten of geannuleerde dossiers kunnen niet meer gewijzigd worden.

Statussen: Niet gestart > In uitvoering > Voltooid.

## Rechten

Buitendienst / Gebruiker: lezen, wijzigen, aanmaken (geen verwijderen). Multi-company: alleen keuringen van de actieve bedrijven.

## Technische gegevens

- Technische naam: `fieldservice_dossier_wagon_intake`
- Versie: 18.0.1.10.0
- Hangt af van: `fieldservice_dossier`, `fieldservice_equipment_stock`

### Toegangsrechten (L = lezen, S = schrijven, A = aanmaken, V = verwijderen)

| Model | Groep | L | S | A | V |
|---|---|---|---|---|---|
| `fsm.wagon.intake` | Buitendienst / Gebruiker | ja | ja | ja | - |
| `fsm.wagon.intake.line` | Buitendienst / Gebruiker | ja | ja | ja | - |

### Recordregels

- Intake company: alleen records van de bedrijven die de gebruiker actief heeft geselecteerd; geldt voor alle gebruikers (globale regel).
- Intake line company: alleen records van de bedrijven die de gebruiker actief heeft geselecteerd; geldt voor alle gebruikers (globale regel).
