# Remtest

`fieldservice_brake_test` · RSN-module (aangepast of ontwikkeld voor RSN)

[Terug naar de inhoud](../README.md)

Digitaal remtestprotocol FG04-01_03-03.01 'Remtestprotocol volgens VPI' (Bremsprüfprotokoll, VPI 07 Anhang 13), per werkorder. Menu: Dossiers > Remtesten.

## Workflow

1. Op het dossier een lijn **Remtest** (code RT) toevoegen en aan een werkorder koppelen.
2. Technieker tikt op de werkorder **Remtest invullen** (oranje; groen **Remtest klaar** als ze klaar is).
3. Voorgevuld: wagonnummer, order, houdermarkering, klantreferentie, UIC-code en remopschrift (gedeeld met de wagon), technieker, de 12 werken en 28 meetrijen. Nominale, minimale en maximale waarden komen van de vorige remtest van de wagon.
4. Werken: knoppen **OK** / **Niet OK**; de (M)-werken ook **Niet uitgevoerd (mobiel)**. Bij Niet OK zonder opmerking opent het werk om een opmerking in te geven.
5. Metingen: alleen de rijen die de wagon heeft. Waarden buiten min/max worden rood. Een 0 telt als leeg; lege rijen worden niet afgedrukt.
6. Eindresultaat wordt voorgesteld (OK / Niet OK-knoppen). OK ondanks een afwijking vraagt een reden.
7. **Voltooien** vergrendelt de test; status **Te valideren**.
8. Een **Remtest-validator** (niet de technieker die de test uitvoerde) kiest **Valideren** of **Afwijzen**. Pas na validatie is de dossierlijn klaar (geslaagd of mislukt).
9. **Corrigeren** (alleen validator, op een gevalideerde test) maakt een nieuwe bewerkbare kopie; de oude wordt Vervangen.
10. **Afdrukken** / **Afdrukvoorbeeld**: tweetalig Duits/Nederlands zoals het papieren formulier. De printknop staat ook rechts op de dossierlijn (zodra er een remtest is).

Statussen: Niet gestart > In uitvoering > Te valideren > Gevalideerd (> Vervangen).

## Configuratie (Manager)

Dossiers > Configuratie > Soorten remtest, Remtestwerken (Duitse en Nederlandse printtekst, (M)-vlag), Remtestmetingen (eenheid, grenzen, toleranties), Remproeftoestellen (naam en serienummer), Printlayouts remtest.

## Rechten

- Invullen en voltooien: Buitendienst / Gebruiker.
- Valideren, afwijzen, corrigeren: **Remtest-validator** (bevat Buitendienst / Gebruiker). De validator mag niet de uitvoerder zijn.
- Keuzelijsten: Buitendienst / Gebruiker lezen, Manager beheren. Multi-company zoals de andere formulieren.

## Technische gegevens

- Technische naam: `fieldservice_brake_test`
- Versie: 18.0.1.1.0
- Hangt af van: `fieldservice_dossier`, `fieldservice_equipment_stock`
- Menu's:
  - Dossiers > Remtesten
  - Dossiers > Configuratie > Soorten remtest
  - Dossiers > Configuratie > Remtestwerken
  - Dossiers > Configuratie > Remtestmetingen
  - Dossiers > Configuratie > Remproeftoestellen
  - Dossiers > Configuratie > Printlayouts remtest
- Nieuwe gebruikersgroepen:
  - Remtest-validator (`fieldservice_brake_test.group_brake_test_validator`)

### Toegangsrechten (L = lezen, S = schrijven, A = aanmaken, V = verwijderen)

| Model | Groep | L | S | A | V |
|---|---|---|---|---|---|
| `fsm.brake.test` | Buitendienst / Gebruiker | ja | ja | ja | - |
| `fsm.brake.test` | Buitendienst / Manager | ja | ja | ja | ja |
| `fsm.brake.test.work.line` | Buitendienst / Gebruiker | ja | ja | ja | ja |
| `fsm.brake.test.measure.line` | Buitendienst / Gebruiker | ja | ja | ja | ja |
| `fsm.brake.test.type` | Buitendienst / Gebruiker | ja | - | - | - |
| `fsm.brake.test.type` | Buitendienst / Manager | ja | ja | ja | ja |
| `fsm.brake.test.work` | Buitendienst / Gebruiker | ja | - | - | - |
| `fsm.brake.test.work` | Buitendienst / Manager | ja | ja | ja | ja |
| `fsm.brake.test.measure.type` | Buitendienst / Gebruiker | ja | - | - | - |
| `fsm.brake.test.measure.type` | Buitendienst / Manager | ja | ja | ja | ja |
| `fsm.brake.test.device` | Buitendienst / Gebruiker | ja | - | - | - |
| `fsm.brake.test.device` | Buitendienst / Manager | ja | ja | ja | ja |
| `fsm.brake.test.form` | Buitendienst / Gebruiker | ja | - | - | - |
| `fsm.brake.test.form` | Buitendienst / Manager | ja | ja | ja | ja |
| `fsm.brake.test.reject` | Remtest-validator | ja | ja | ja | ja |

### Recordregels

- Brake test: multi-company: alleen records van de bedrijven die de gebruiker actief heeft geselecteerd; geldt voor alle gebruikers (globale regel).
- Brake test work line: multi-company: alleen records van de bedrijven die de gebruiker actief heeft geselecteerd; geldt voor alle gebruikers (globale regel).
- Brake test measurement line: multi-company: alleen records van de bedrijven die de gebruiker actief heeft geselecteerd; geldt voor alle gebruikers (globale regel).
- Brake test device: multi-company: alleen records van de bedrijven die de gebruiker actief heeft geselecteerd; geldt voor alle gebruikers (globale regel).
