# Buitendienst (basis)

`fieldservice` · OCA-module (afhankelijkheid, standaard)

[Terug naar de inhoud](../README.md)

De basismodule van de buitendienst (OCA Field Service). Alle andere modules bouwen erop voort. Ze beheert werkorders, locaties, medewerkers, teams, apparatuur (bij RSN: wagons en locomotieven) en statussen.

## Wat zit erin

- **Werkorders** (Buitendienst > Operaties > Alle werkorders): één opdracht voor één wagon of locomotief, met klant, locatie, team, medewerker(s), planning, instructies en status.
- **Locaties en klanten** (Stamgegevens): de plaats waar gewerkt wordt en de klant aan wie gefactureerd wordt.
- **Medewerkers** (Stamgegevens > Medewerkers): de buitendienstmedewerkers (`fsm.person`). Een medewerker is gekoppeld aan een contactpersoon; voor de mobiele weergave en de urenstaten moet die contactpersoon dezelfde zijn als die van de login-gebruiker.
- **Teams** (Configuratie > Medewerkers > Teams): bv. Locomotive, Werkplaats. Het team bepaalt de dashboards en, met de mobiele module, de vereenvoudigde telefoonweergave.
- **Apparatuur** (Stamgegevens > Apparatuur): elke wagon of locomotief. In deze fork heeft apparatuur ook een tabblad Wielstellen (zie `fieldservice_vtg_wheelsets`).
- **Statussen** (Configuratie > Statussen): de stappen van een werkorder. Standaard o.a. Nieuw, Ingepland, In uitvoering (RSN), Voltooid, Geannuleerd. De RSN-statussen en hun volgorde staan in de RSN-database en zijn niet in de code vastgelegd.
- **Sjablonen** (Stamgegevens > Sjablonen): vooraf ingevulde instructies, werkordertype, duur en (met `fieldservice_activity`) activiteiten.

## Workflow werkorder

1. Werkorder aanmaken: vanuit een dossierlijn (aanbevolen, zie Dossiers), vanuit een klantorder, of manueel.
2. Team, medewerker en geplande datum invullen. Met een sjabloon worden instructies en activiteiten ingevuld.
3. Uitvoeren: de status gaat naar In uitvoering (op de telefoon via Start).
4. Voltooien: knop Voltooien of Stop op de telefoon. Daarbij lopen de controles van de andere modules (urenstaten of kosten, verplichte activiteiten, enz.).
5. Na Voltooid: rapport, vrijgave en facturatie (zie de betreffende modules).

## Opmerking over 'alleen eigen documenten'

De recordregel 'FSM Orders Entry (only own)' filtert in deze fork alleen op bedrijf. Een gebruiker met Buitendienst / Gebruiker (alleen eigen documenten) ziet dus alle werkorders van zijn bedrijven, niet alleen de eigen. De beperking tot toegewezen werkorders komt alleen van de groep Voorbereider vrijgaveconcept (zie `fieldservice_release`).

## Rechten

- Menu Buitendienst: minstens Buitendienst / Gebruiker (alleen eigen documenten).
- Werkorders aanmaken: Buitendienst / Gebruiker (alleen eigen documenten) en hoger (recht uit `fieldservice_technician`; deze module zelf geeft het alleen aan Dispatcher). Verwijderen: Buitendienst / Dispatcher of Manager.
- Rapportering: Dispatcher. Configuratie: Manager.
- Menu's Apparatuur: extra groep Buitendienstapparatuur beheren. Teams en tags: Buitendienstteams beheren, Buitendiensttags beheren. Sjablonen: Sjablonen Buitendienstwerkorders beheren.

## Technische gegevens

- Technische naam: `fieldservice`
- Versie: 18.0.5.7.4
- Hangt af van: `base_territory`, `base_geolocalize`, `resource`, `contacts`, `hr`
- Menu's:
  - Buitendienst > Dashboard > Teams (alleen voor: Buitendienstteams beheren)
  - Buitendienst > Dashboard > Werkorders
  - Buitendienst > Dashboard > Apparatuur (alleen voor: Buitendienstapparatuur beheren)
  - Buitendienst > Operaties > Alle werkorders
  - Buitendienst > Stamgegevens > Klanten
  - Buitendienst > Stamgegevens > Locaties
  - Buitendienst > Stamgegevens > Medewerkers
  - Buitendienst > Stamgegevens > Apparatuur (alleen voor: Buitendienstapparatuur beheren)
  - Buitendienst > Stamgegevens > Locatiemedewerkers
  - Buitendienst > Stamgegevens > Sjablonen (alleen voor: Sjablonen Buitendienstwerkorders beheren)
  - Buitendienst > Rapportering > Werkorders
  - Buitendienst > Rapportering > Apparatuur (alleen voor: Buitendienstapparatuur beheren)
  - Buitendienst > Rapportering > Locaties
  - Buitendienst > Configuratie > Instellingen
  - Buitendienst > Configuratie > Statussen
  - Buitendienst > Configuratie > Werkorders > Tags (alleen voor: Buitendiensttags beheren)
  - Buitendienst > Configuratie > Werkorders > Werkordertypes (alleen voor: Buitendienst / Manager)
  - Buitendienst > Configuratie > Medewerkers > Teams (alleen voor: Buitendienstteams beheren)
  - Buitendienst > Configuratie > Medewerkers > Categorieën (alleen voor: Categorieën Buitendienstmedewerkers beheren)
- Nieuwe gebruikersgroepen:
  - Buitendienst / Gebruiker (alleen eigen documenten) (`fieldservice.group_fsm_user_own`)
  - Buitendienst / Gebruiker (`fieldservice.group_fsm_user`)
  - Buitendienst / Dispatcher (`fieldservice.group_fsm_dispatcher`)
  - Buitendienst / Manager (`fieldservice.group_fsm_manager`)
  - Buitendienstteams beheren (`fieldservice.group_fsm_team`)
  - Categorieën Buitendienstmedewerkers beheren (`fieldservice.group_fsm_category`)
  - Buitendiensttags beheren (`fieldservice.group_fsm_tag`)
  - Buitendienstapparatuur beheren (`fieldservice.group_fsm_equipment`)
  - Sjablonen Buitendienstwerkorders beheren (`fieldservice.group_fsm_template`)
  - Gebieden beheren (`fieldservice.group_fsm_territory`)

### Toegangsrechten (L = lezen, S = schrijven, A = aanmaken, V = verwijderen)

| Model | Groep | L | S | A | V |
|---|---|---|---|---|---|
| `fsm.stage` | Buitendienst / Gebruiker (alleen eigen documenten) | ja | - | - | - |
| `fsm.stage` | Buitendienst / Manager | ja | ja | ja | ja |
| `fsm.tag` | Buitendienst / Gebruiker (alleen eigen documenten) | ja | - | - | - |
| `fsm.tag` | Buitendienst / Manager | ja | ja | ja | ja |
| `fsm.person` | Buitendienst / Gebruiker (alleen eigen documenten) | ja | ja | - | - |
| `fsm.person` | Buitendienst / Manager | ja | ja | ja | ja |
| `fsm.location` | Buitendienst / Gebruiker (alleen eigen documenten) | ja | ja | - | - |
| `fsm.location` | Buitendienst / Dispatcher | ja | ja | ja | - |
| `fsm.order` | Buitendienst / Gebruiker (alleen eigen documenten) | ja | ja | - | - |
| `fsm.order` | Buitendienst / Dispatcher | ja | ja | ja | ja |
| `fsm.equipment` | Buitendienst / Gebruiker (alleen eigen documenten) | ja | ja | ja | - |
| `fsm.equipment` | Buitendienst / Manager | ja | ja | ja | ja |
| `fsm.equipment.wheelset` | Buitendienst / Gebruiker (alleen eigen documenten) | ja | ja | ja | - |
| `fsm.equipment.wheelset` | Buitendienst / Manager | ja | ja | ja | ja |
| `fsm.category` | Buitendienst / Gebruiker (alleen eigen documenten) | ja | - | - | - |
| `fsm.category` | Buitendienst / Manager | ja | ja | ja | ja |
| `fsm.template` | Buitendienst / Gebruiker (alleen eigen documenten) | ja | - | - | - |
| `fsm.template` | Buitendienst / Manager | ja | ja | ja | ja |
| `fsm.team` | Buitendienst / Gebruiker (alleen eigen documenten) | ja | - | - | - |
| `fsm.team` | Buitendienst / Manager | ja | ja | ja | ja |
| `fsm.location.person` | Buitendienst / Gebruiker (alleen eigen documenten) | ja | ja | - | - |
| `fsm.location.person` | Buitendienst / Manager | ja | ja | ja | ja |
| `fsm.order.type` | Buitendienst / Gebruiker (alleen eigen documenten) | ja | ja | - | - |
| `fsm.order.type` | Buitendienst / Manager | ja | ja | ja | ja |
| `fsm.person.calendar.filter` | Buitendienst / Gebruiker (alleen eigen documenten) | ja | ja | ja | ja |
| `fsm.wizard` | Buitendienst / Dispatcher | ja | ja | ja | - |
| `fsm.order.sign.wizard` | Buitendienst / Gebruiker (alleen eigen documenten) | ja | ja | ja | - |

### Recordregels

- FSM Orders Entry: alleen records van de bedrijven die de gebruiker actief heeft geselecteerd; geldt voor alle gebruikers (globale regel).
- FSM Orders Entry (only own): alleen records van de bedrijven die de gebruiker actief heeft geselecteerd; geldt voor Buitendienst / Gebruiker (alleen eigen documenten).
- FSM Orders Entry: alle records (heft een beperkende regel op); geldt voor Buitendienst / Gebruiker.
- FSM Templates Entry: alleen records van de bedrijven die de gebruiker actief heeft geselecteerd; geldt voor alle gebruikers (globale regel).
- FSM Teams Entry: alleen records van de bedrijven die de gebruiker actief heeft geselecteerd; geldt voor alle gebruikers (globale regel).
- FSM Tags Entry: alleen records van de bedrijven die de gebruiker actief heeft geselecteerd; geldt voor alle gebruikers (globale regel).
- FSM Categories Entry: alleen records van de bedrijven die de gebruiker actief heeft geselecteerd; geldt voor alle gebruikers (globale regel).
- FSM Equipments Entry: alleen records van de bedrijven die de gebruiker actief heeft geselecteerd; geldt voor alle gebruikers (globale regel).
- FSM Stage Entry: alleen records van de bedrijven die de gebruiker actief heeft geselecteerd; geldt voor alle gebruikers (globale regel).
