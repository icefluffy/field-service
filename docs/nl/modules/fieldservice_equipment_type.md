# Uitrustingstypes

`fieldservice_equipment_type` · RSN-module (aangepast of ontwikkeld voor RSN)

[Terug naar de inhoud](../README.md)

Keuzelijst met types apparatuur (bv. wagontype, locomotief). Het type staat op de wagon.

Menu: Buitendienst > Stamgegevens > Uitrustingstypes (alleen met Buitendienstapparatuur beheren).

## Technische gegevens

- Technische naam: `fieldservice_equipment_type`
- Versie: 18.0.1.0.2
- Hangt af van: `fieldservice`
- Menu's:
  - Buitendienst > Stamgegevens > Uitrustingstypes (alleen voor: Buitendienstapparatuur beheren)

### Toegangsrechten (L = lezen, S = schrijven, A = aanmaken, V = verwijderen)

| Model | Groep | L | S | A | V |
|---|---|---|---|---|---|
| `fsm.equipment.type` | Buitendienst / Gebruiker (alleen eigen documenten) | ja | - | - | - |
| `fsm.equipment.type` | Buitendienst / Manager | ja | ja | ja | ja |
