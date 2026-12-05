# JNS-controle

`fieldservice_jns_check` · RSN-module (aangepast of ontwikkeld voor RSN)

[Terug naar de inhoud](../README.md)

Digitale JNS-controle (JNS Gotthard / Broken Wheels), formulier FG04-01_03-01.03, als eigen dossierlijn. Werkt zoals de Opname wielstellen. Menu: Dossiers > JNS-controles.

## Workflow

1. Op het dossier een lijn **JNS-controle** toevoegen (niet automatisch) en aan een werkorder koppelen.
2. Kolom **JNS layout** op de lijn: welke afdruklay-out (RSN standaard, of Lineas, VPI, MII, HUPAC). Wordt voorgesteld op basis van klant, houder of eigenaar en kan altijd gewijzigd worden.
3. Knop **JNS-controle** op de lijn of de grote knop bovenaan de werkorder (oranje **JNS-controle invullen**, groen **JNS-controle afgerond**). Eén actieve controle per werkorder; posities 1-8 voorgevuld uit de wagon.
4. Invullen: uitvoerder, datum, werkplaats/mobiel team, redenen (keuzelijst), vervangen remblokken en wielstellen, meetinstrumenten. Per rij: controletype EC/E1/E2, klanktest, resultaat OK/Niet OK, schadetypes kant A en B (keuzelijst), GCU-codes, diameter, witte streep, vervangend wielstel.
5. **Afronden** vraagt een uitvoerder, minstens één reden en één rij, en per rij wielstelnummer (NA als onleesbaar), controletype en resultaat. Waarschuwing als E2 gebruikt wordt terwijl een reden dat niet toelaat (blokkeert niet).
6. **Corrigeren** en **Afdrukken** / **Afdrukvoorbeeld** zoals bij de Opname wielstellen.

## Configuratie (Manager)

Dossiers > Configuratie > JNS-redenen, JNS-schadetypes, JNS-afdruklay-outs (met logo per klant).

## Rechten

Buitendienst / Gebruiker: controles lezen, wijzigen, aanmaken; keuzelijsten alleen lezen. Manager: alles. Multi-company: de wagon moet tot een actief bedrijf van de gebruiker horen, anders geeft de telefoon een toegangsfout.

## Technische gegevens

- Technische naam: `fieldservice_jns_check`
- Versie: 18.0.1.2.0
- Hangt af van: `fieldservice_dossier`, `fieldservice_damage_codes`, `fieldservice_equipment_stock`
- Menu's:
  - Dossiers > JNS-controles
  - Dossiers > Configuratie > JNS-redenen
  - Dossiers > Configuratie > JNS-schadetypes
  - Dossiers > Configuratie > JNS-afdruklay-outs

### Toegangsrechten (L = lezen, S = schrijven, A = aanmaken, V = verwijderen)

| Model | Groep | L | S | A | V |
|---|---|---|---|---|---|
| `fsm.jns.check` | Buitendienst / Gebruiker | ja | ja | ja | - |
| `fsm.jns.check` | Buitendienst / Manager | ja | ja | ja | ja |
| `fsm.jns.check.line` | Buitendienst / Gebruiker | ja | ja | ja | ja |
| `fsm.jns.reason` | Buitendienst / Gebruiker | ja | - | - | - |
| `fsm.jns.reason` | Buitendienst / Manager | ja | ja | ja | ja |
| `fsm.jns.damage.type` | Buitendienst / Gebruiker | ja | - | - | - |
| `fsm.jns.damage.type` | Buitendienst / Manager | ja | ja | ja | ja |
| `fsm.jns.form` | Buitendienst / Gebruiker | ja | - | - | - |
| `fsm.jns.form` | Buitendienst / Manager | ja | ja | ja | ja |

### Recordregels

- JNS check: multi-company: alleen records van de bedrijven die de gebruiker actief heeft geselecteerd; geldt voor alle gebruikers (globale regel).
- JNS check line: multi-company: alleen records van de bedrijven die de gebruiker actief heeft geselecteerd; geldt voor alle gebruikers (globale regel).
