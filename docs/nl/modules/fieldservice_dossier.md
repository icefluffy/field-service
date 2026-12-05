# Dossiers

`fieldservice_dossier` · RSN-module (aangepast of ontwikkeld voor RSN)

[Terug naar de inhoud](../README.md)

Een **dossier** bundelt alles van één wagonbezoek: klant, wagon, team, coördinator, de inspectielijnen en de werkorders die eraan gekoppeld zijn. Het dossier volgt de keuringen, laat ze goedkeuren en factureert de voltooide werkorders samen.

Menu: **Dossiers** (hoofdmenu) met Dashboard, Dossiers, Inspectieoverzicht en (voor Manager) Configuratie > Inspectietypes.

## Statussen dossier

Concept > Gepland > In uitvoering > Wacht op goedkeuring > Goedgekeurd > Afgesloten. Daarnaast Geannuleerd.

| Knop | Wat gebeurt er | Wie |
|---|---|---|
| Plannen | Concept naar Gepland | Buitendienst / Gebruiker |
| Werk starten | naar In uitvoering (gebeurt ook automatisch zodra een gekoppelde werkorder start) | Buitendienst / Gebruiker |
| Goedkeuring aanvragen | naar Wacht op goedkeuring; controleert dat alle verplichte inspectielijnen klaar zijn | Buitendienst / Gebruiker |
| Goedkeuren | naar Goedgekeurd; controleert ook de resultaten | Dossiergoedkeurder |
| Afwijzen | terug, met verplichte goedkeuringsnotitie | Dossiergoedkeurder |
| Afsluiten | naar Afgesloten; als de goedkeuringslijn verplicht is moet het dossier Goedgekeurd zijn | Buitendienst / Gebruiker |
| Terug naar concept, Annuleren | | Buitendienst / Gebruiker |
| Factuur aanmaken / Eén factuur aanmaken | conceptfactuur voor de voltooide werkorders van het dossier | Buitendienst / Gebruiker + factuurrechten (zie Facturatie) |
| Wielstellen invoeren | opent de Opname wielstellen van de lijn | Buitendienst / Gebruiker |

Wijzigt een resultaat na de goedkeuring, dan vervalt de goedkeuring en moet opnieuw goedgekeurd worden.

## Inspectielijnen

Elke lijn heeft een inspectietype, een gekoppelde werkorder (knop +), een status (Niet gestart, Gepland, In uitvoering, Voltooid, Geannuleerd) en een resultaat (In behandeling, Geslaagd, Geslaagd met opmerkingen, Mislukt, Niet van toepassing). Standaard inspectietypes: Opname Wielstellen (vroeger Wielstelrapport), Ingangskeuring, Goedkeuring, Varia, Ketelproef 4/5 jaar, Ketelproef 8 jaar, Revisie, Ombouwing, Atmosfeer Cont, Uitgangskeuring, Speciale instructies. De formuliermodules voegen JNS-controle (JNS) en Remtest (RT) toe; die worden niet automatisch op nieuwe dossiers gezet.

De formulieren (Ingangskeuring, Opname wielstellen, JNS-controle, Remtest) zetten zelf hun lijn op In uitvoering en Voltooid. De lijn moet eerst aan een werkorder gekoppeld zijn.

## Facturatiestatus

Niets te factureren, Te factureren, Gedeeltelijk gefactureerd, Volledig gefactureerd.

## Configuratie

Dossiers > Configuratie > Inspectietypes (Manager): naam, code, volgorde, 'Gecontroleerde goedkeuring' (status alleen via de goedkeuringsknop), 'Toevoegen aan elk nieuw dossier', 'Standaard verplicht' en 'Geldigheid (maanden)' (een geslaagd resultaat krijgt een geldig-tot-datum). Buitendienst / Gebruiker kan de types alleen lezen.

## Rechten

- Dossiers lezen, wijzigen, aanmaken: Buitendienst / Gebruiker. Verwijderen: Manager.
- Goedkeuren en Afwijzen: **Dossiergoedkeurder** (bevat Buitendienst / Gebruiker).
- Multi-company: de gebruiker ziet alleen dossiers van bedrijven die hij actief heeft geselecteerd.

## Technische gegevens

- Technische naam: `fieldservice_dossier`
- Versie: 18.0.1.2.1
- Hangt af van: `fieldservice`, `fieldservice_isp_account`, `fieldservice_add_wagon_to_invoice`, `fieldservice_worker_teams`
- Menu's:
  - Dossiers > Dashboard > Dossiers
  - Dossiers > Dossiers
  - Dossiers > Inspectieoverzicht
  - Dossiers > Configuratie > Inspectietypes
- Nieuwe gebruikersgroepen:
  - Dossiergoedkeurder (`fieldservice_dossier.group_dossier_approver`)

### Toegangsrechten (L = lezen, S = schrijven, A = aanmaken, V = verwijderen)

| Model | Groep | L | S | A | V |
|---|---|---|---|---|---|
| `fsm.dossier` | Buitendienst / Gebruiker | ja | ja | ja | - |
| `fsm.dossier` | Buitendienst / Manager | ja | ja | ja | ja |
| `fsm.dossier.inspection` | Buitendienst / Gebruiker | ja | ja | ja | ja |
| `fsm.dossier.inspection` | Buitendienst / Manager | ja | ja | ja | ja |
| `fsm.dossier.inspection.type` | Buitendienst / Gebruiker | ja | - | - | - |
| `fsm.dossier.inspection.type` | Buitendienst / Manager | ja | ja | ja | ja |
| `fsm.dossier.invoice.wizard` | Buitendienst / Gebruiker | ja | ja | ja | ja |
| `fsm.dossier.invoice.wizard.line` | Buitendienst / Gebruiker | ja | ja | ja | ja |

### Recordregels

- FSM Dossier: multi-company: alleen records van de bedrijven die de gebruiker actief heeft geselecteerd; geldt voor alle gebruikers (globale regel).
- FSM Dossier Inspection: multi-company: alleen records van de bedrijven die de gebruiker actief heeft geselecteerd; geldt voor alle gebruikers (globale regel).
