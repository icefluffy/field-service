# Wagons als apparatuur en serienummer

`fieldservice_equipment_stock` · OCA-module (afhankelijkheid, standaard)

[Terug naar de inhoud](../README.md)

Koppelt apparatuur aan voorraadproducten en serienummers. Bij RSN is elke wagon een serienummer (lot) van een wagonproduct (bv. [WAG] Generic Wagon) en tegelijk een stuk apparatuur.

## Wat het doet

- Apparatuur aanmaken vanuit een levering of ontvangst van een product met serienummer (instellen op het product: tracering per uniek serienummer en het vinkje 'Creates FSM Equipment', en op het bewerkingstype).
- Controle van het wagonnummer (12 cijfers met controlecijfer volgens UIC) en van containernummers.
- Wagoneigenschappen op het wagonproduct, automatisch toegevoegd: o.a. Revisiekader, Revisiedatum, UIC-code, Tarra, Type, Remopschrift. Deze worden gedeeld door de Ingangskeuring, Opname wielstellen, JNS-controle en Remtest: wat op het ene formulier wordt ingevuld, staat ook op de wagon.

## Rechten

Wagons bekijken en wijzigen: Buitendienst / Gebruiker (alleen eigen documenten) mag apparatuur lezen, wijzigen en aanmaken. Het menu Apparatuur vraagt extra Buitendienstapparatuur beheren.

## Technische gegevens

- Technische naam: `fieldservice_equipment_stock`
- Versie: 18.0.1.1.0
- Hangt af van: `fieldservice_stock`

### Toegangsrechten (L = lezen, S = schrijven, A = aanmaken, V = verwijderen)

| Model | Groep | L | S | A | V |
|---|---|---|---|---|---|
| `stock.picking.type` | Portaalgebruiker | ja | - | - | - |
