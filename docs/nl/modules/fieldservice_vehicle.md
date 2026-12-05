# Voertuigen

`fieldservice_vehicle` · OCA-module (afhankelijkheid, standaard)

[Terug naar de inhoud](../README.md)

Voertuigen van de buitendienst met chauffeur, toe te wijzen aan een werkorder. Menu: Buitendienst > Stamgegevens > Voertuigen.

Rechten: groep Voertuigen beheren; die is in deze opzet automatisch inbegrepen bij Buitendienst / Gebruiker.

## Technische gegevens

- Technische naam: `fieldservice_vehicle`
- Versie: 18.0.1.0.1
- Hangt af van: `fieldservice`
- Menu's:
  - Buitendienst > Stamgegevens > Voertuigen (alleen voor: Voertuigen beheren)
  - Buitendienst > Rapportering > Voertuigen (alleen voor: Voertuigen beheren)
- Nieuwe gebruikersgroepen:
  - Voertuigen beheren (`fieldservice_vehicle.group_fsm_vehicle`)

### Toegangsrechten (L = lezen, S = schrijven, A = aanmaken, V = verwijderen)

| Model | Groep | L | S | A | V |
|---|---|---|---|---|---|
| `fsm.vehicle` | Buitendienst / Gebruiker | ja | - | - | - |
| `fsm.vehicle` | Buitendienst / Manager | ja | ja | ja | ja |
