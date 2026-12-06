# Vrijgave voor gebruik

`fieldservice_release` · RSN-module (aangepast of ontwikkeld voor RSN)

[Terug naar de inhoud](../README.md)

Het vrijgaveformulier (Vrijgave wagon) na de werken: controles, beslissing en handtekeningen van technieker en verantwoordelijke. Bij het afronden worden de gegevens vastgelegd (snapshot).

## Workflow

1. Werkorder uitgevoerd. Een Dispatcher maakt het formulier met **Vrijgaveformulier aanmaken**, of de technieker met de groep Voorbereider vrijgaveconcept bereidt een concept voor met **Conceptvrijgave voorbereiden**.
2. Controles invullen (OK / NOK / NVT), bv. 'Werken uitgevoerd volgens order', 'Logboek nagezien', 'Algemene visuele controle van het voertuig'.
3. Beslissing kiezen: Vrijgave voor gebruik zonder beperkingen, Vrijgave voor gebruik met beperkingen, Geen vrijgave voor gebruik, of Vrijgave beperkt tot de uitgevoerde werken.
4. De technieker tekent als technieker.
5. Een Dispatcher of Manager tekent als verantwoordelijke en klikt **Vrijgeven voor gebruik**. Het formulier wordt Vrijgegeven; de gegevens (wagens, uren, kosten) worden vastgelegd en kunnen niet meer teruggezet worden.
6. Afdrukken: **Voorbeeld vrijgave** / **Vrijgave afdrukken**, en de mobiele versie **Voorbeeld mobiel vrijgaveformulier** / **Mobiel vrijgaveformulier afdrukken**.

Statussen: Concept > Vrijgegeven, of Geannuleerd. **Terugzetten naar concept** en **Annuleren** alleen in concept, door Dispatcher of Manager.

## Rechten

| Actie | Voorbereider vrijgaveconcept | Dispatcher / Manager |
|---|---|---|
| Vrijgaveformulier aanmaken | - | ja |
| Concept voorbereiden en invullen | ja | ja |
| Tekenen als technieker | ja | ja |
| Tekenen als verantwoordelijke, Vrijgeven voor gebruik | - | ja |
| Annuleren, Terugzetten naar concept | - | ja |

Belangrijk: een gebruiker met **Voorbereider vrijgaveconcept** die geen Dispatcher of Manager is, ziet alleen werkorders waarop hij als medewerker staat (hoofdmedewerker of één van de medewerkers). Dat geldt voor alle werkorders, niet alleen voor de vrijgave. Zonder deze groep (en zonder Dispatcher) heeft een gebruiker geen toegang tot het vrijgaveformulier.

## Technische gegevens

- Technische naam: `fieldservice_release`
- Versie: 18.0.1.1.23
- Hangt af van: `fieldservice_isp_account`, `fieldservice_equipment_stock`, `fieldservice_crm`, `fieldservice_size`
- Nieuwe gebruikersgroepen:
  - Voorbereider vrijgaveconcept (`fieldservice_release.group_release_draft_preparer`)

### Toegangsrechten (L = lezen, S = schrijven, A = aanmaken, V = verwijderen)

| Model | Groep | L | S | A | V |
|---|---|---|---|---|---|
| `fsm.release` | Buitendienst / Manager | ja | ja | ja | ja |
| `fsm.release` | Buitendienst / Dispatcher | ja | ja | ja | - |
| `fsm.release.equipment` | Buitendienst / Manager | ja | ja | ja | ja |
| `fsm.release.equipment` | Buitendienst / Dispatcher | ja | ja | ja | - |
| `fsm.release.contractor.cost` | Buitendienst / Manager | ja | ja | ja | ja |
| `fsm.release.contractor.cost` | Buitendienst / Dispatcher | ja | ja | ja | - |
| `fsm.release.timesheet` | Buitendienst / Manager | ja | ja | ja | ja |
| `fsm.release.timesheet` | Buitendienst / Dispatcher | ja | ja | ja | - |
| `fsm.release` | Voorbereider vrijgaveconcept | ja | ja | ja | - |
| `fsm.release.equipment` | Voorbereider vrijgaveconcept | ja | - | - | - |
| `fsm.release.contractor.cost` | Voorbereider vrijgaveconcept | ja | - | - | - |
| `fsm.release.timesheet` | Voorbereider vrijgaveconcept | ja | - | - | - |

### Recordregels

- fsm.release: assigned worker release access: alleen records van werkorders waarop de gebruiker als medewerker staat; geldt voor Voorbereider vrijgaveconcept.
- fsm.release: preserve dispatcher/manager release access: alle records (heft een beperkende regel op); geldt voor Buitendienst / Dispatcher, Buitendienst / Manager.
- fsm.release.equipment: assigned worker release access: alleen records van werkorders waarop de gebruiker als medewerker staat; geldt voor Voorbereider vrijgaveconcept.
- fsm.release.equipment: preserve dispatcher/manager release access: alle records (heft een beperkende regel op); geldt voor Buitendienst / Dispatcher, Buitendienst / Manager.
- fsm.release.contractor.cost: assigned worker release access: alleen records van werkorders waarop de gebruiker als medewerker staat; geldt voor Voorbereider vrijgaveconcept.
- fsm.release.contractor.cost: preserve dispatcher/manager release access: alle records (heft een beperkende regel op); geldt voor Buitendienst / Dispatcher, Buitendienst / Manager.
- fsm.release.timesheet: assigned worker release access: alleen records van werkorders waarop de gebruiker als medewerker staat; geldt voor Voorbereider vrijgaveconcept.
- fsm.release.timesheet: preserve dispatcher/manager release access: alle records (heft een beperkende regel op); geldt voor Buitendienst / Dispatcher, Buitendienst / Manager.
- fsm.release, fsm.release.equipment, fsm.release.contractor.cost, fsm.release.timesheet: multi-company: alleen records van de eigen bedrijven (globale regel). Sinds 18.0.1.1.23 staat de bedrijfsvoorwaarde in deze aparte regels en niet meer in de regels voor de toegewezen medewerker. Anders schakelde Odoo bij een toegangsfout automatisch van bedrijf en herlaadde het de pagina zonder einde.
- Worker release preparers: read assigned orders only: voor een Voorbereider vrijgaveconcept die geen Dispatcher of Manager is: alleen werkorders waarop hij/zij als medewerker staat; voor alle andere gebruikers geen extra beperking; geldt voor alle gebruikers (globale regel).
