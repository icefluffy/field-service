# Revisiekader

`fieldservice_revision_frame` · RSN-module (aangepast of ontwikkeld voor RSN)

[Terug naar de inhoud](../README.md)

Leest het revisiekader zoals het op de wagon staat (bv. `6 REV 975 30/10/26`) en verdeelt het over aparte wagonvelden, zonder dat de technieker anders moet typen.

## Werking

1. De technieker typt het revisiekader in het bestaande veld (Opname wielstellen, ingangskeuring of wagon).
2. Na opslaan worden ingevuld: **Revisiecyclus** (jaren), **Revisiewerkplaats** (code), **Revisiedatum** en **Revisieverlenging** (bv. 3M, alleen als die in het kader staat).
3. De wagon krijgt de status **Gelezen** of **Te controleren**, met de reden. Opslaan mislukt nooit door het kader.

Regels: er wordt niets geraden. Een oudere datum dan de huidige revisiedatum verandert niets; een nieuwere datum vervangt alle vier de velden. Datums in de toekomst en cycli buiten 1-15 jaar worden niet overgenomen.

## Beheer

- Dossiers > Configuratie > **Revisiewerkplaatsen**: lijst van werkplaatsen met hun codes (eenmalig geladen, wijzigingen blijven bij een upgrade).
- Dossiers > Configuratie > **Te controleren revisiekaders**: wagons met status Te controleren.
- Na het toevoegen van een ontbrekende code: wagons selecteren > Actie > Revisiekader lezen, of de knop **Revisiekader opnieuw lezen**.

## Rechten

Werkplaatsen: Buitendienst / Gebruiker lezen, Manager beheren. Het menu Configuratie vraagt Manager.

## Technische gegevens

- Technische naam: `fieldservice_revision_frame`
- Versie: 18.0.1.0.0
- Hangt af van: `fieldservice_equipment_stock`, `fieldservice_dossier`
- Menu's:
  - Dossiers > Configuratie > Revisiewerkplaatsen
  - Dossiers > Configuratie > Te controleren revisiekaders

### Toegangsrechten (L = lezen, S = schrijven, A = aanmaken, V = verwijderen)

| Model | Groep | L | S | A | V |
|---|---|---|---|---|---|
| `fsm.revision.workshop` | Buitendienst / Gebruiker | ja | - | - | - |
| `fsm.revision.workshop` | Buitendienst / Manager | ja | ja | ja | ja |
| `fsm.revision.workshop.code` | Buitendienst / Gebruiker | ja | - | - | - |
| `fsm.revision.workshop.code` | Buitendienst / Manager | ja | ja | ja | ja |
