# Opname wielstellen

`fieldservice_wheelset_report` · RSN-module (aangepast of ontwikkeld voor RSN)

[Terug naar de inhoud](../README.md)

Digitaal formulier FG04-01_03-01.01 'Opname wielstellen', per werkorder, gekoppeld aan dossier, wagon en serienummer. Menu: Dossiers > Opname wielstellen.

## Workflow

1. Op het dossier de lijn **Opname Wielstellen** aan een werkorder koppelen.
2. **Wielstellen invoeren** (op de lijn of de werkorder) opent het formulier van die werkorder en maakt het aan indien nodig. Eén actief formulier per werkorder.
3. Bij aanmaak zijn posities 1-8 voorgevuld uit het tabblad Wielstellen van de wagon (nummer, type, ton), plus Tarra, UIC-code en Revisiekader uit de wagoneigenschappen.
4. Invullen: per rij IS2/IS3, metingen wielschijf 1 en 2, IS1- en IL-datum en werkplaats, foutklasse (W0/W1/W2/F1/F2), smering (D2/S3/S4/F3), schadecodes. De eerste bewaarde wijziging zet formulier en dossierlijn op In uitvoering.
5. **Voltooien** vraagt: ingevuld door, meetinstrumenten, minstens één rij en een wielstelnummer op elke rij. Daarna is het formulier vergrendeld en worden wielstelnummer, type, ton en Y/B per positie naar de wagon gekopieerd (lege waarden overschrijven niets). De dossierlijn wordt Voltooid, resultaat Niet van toepassing.
6. **Corrigeren** (alleen op een voltooid formulier): het formulier wordt Vervangen en er komt een bewerkbare kopie op dezelfde werkorder.
7. **Afdrukken** / **Afdrukvoorbeeld**: A4 liggend, in de taal van wie het invulde.

Statussen: Niet gestart > In uitvoering > Voltooid (> Vervangen).

HUPAC/Mercitalia-controle: staat automatisch aan als houder, eigenaar of klant HUPAC of Mercitalia bevat. Een diameterverschil van meer dan 10 mm binnen een draaistel of meer dan 20 mm in totaal geeft een waarschuwing (blokkeert niet).

## Rechten

Buitendienst / Gebruiker: lezen, wijzigen, aanmaken. Verwijderen: Manager. Multi-company: alleen formulieren van de actieve bedrijven.

## Technische gegevens

- Technische naam: `fieldservice_wheelset_report`
- Versie: 18.0.1.4.0
- Hangt af van: `fieldservice_dossier`, `fieldservice_vtg_wheelsets`, `fieldservice_damage_codes`, `fieldservice_equipment_stock`
- Menu's:
  - Dossiers > Opname wielstellen

### Toegangsrechten (L = lezen, S = schrijven, A = aanmaken, V = verwijderen)

| Model | Groep | L | S | A | V |
|---|---|---|---|---|---|
| `fsm.wheelset.report` | Buitendienst / Gebruiker | ja | ja | ja | - |
| `fsm.wheelset.report.line` | Buitendienst / Gebruiker | ja | ja | ja | ja |
| `fsm.wheelset.report` | Buitendienst / Manager | ja | ja | ja | ja |

### Recordregels

- Wheelset record: multi-company: alleen records van de bedrijven die de gebruiker actief heeft geselecteerd; geldt voor alle gebruikers (globale regel).
- Wheelset record line: multi-company: alleen records van de bedrijven die de gebruiker actief heeft geselecteerd; geldt voor alle gebruikers (globale regel).
