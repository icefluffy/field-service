# Statusflow werkorder

`fieldservice_isp_flow` · RSN-module (aangepast of ontwikkeld voor RSN)

[Terug naar de inhoud](../README.md)

Standaardstatussen en knoppen voor de werkorder, met controles bij elke stap:

| Knop | Naar status | Voorwaarde |
|---|---|---|
| Bevestigen | Bevestigd | - |
| Aanvragen | Aangevraagd | 'Medewerkers aanvragen' ingevuld |
| Toewijzen | Toegewezen | 'Toegewezen aan' ingevuld |
| Inplannen | Ingepland | geplande start ingevuld |
| Onderweg | Onderweg | - |
| Start | Gestart | 'Werkelijke start' ingevuld |
| Voltooien | Voltooid | 'Werkelijk einde' en 'Oplossing' ingevuld |

Statussen staan in Buitendienst > Configuratie > Statussen en kunnen aangepast worden. RSN gebruikt daarnaast eigen statussen (zoals In uitvoering) die in de RSN-database zijn ingesteld; die staan niet in de code.

## Rechten

Werkorders wijzigen: Buitendienst / Gebruiker (alleen eigen documenten).

## Technische gegevens

- Technische naam: `fieldservice_isp_flow`
- Versie: 18.0.1.0.2
- Hangt af van: `fieldservice`
