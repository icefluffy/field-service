# Groottes

`fieldservice_size` · OCA-module (afhankelijkheid, standaard)

[Terug naar de inhoud](../README.md)

OCA-module: groottes (met maateenheid) voor locaties en werkorders, beheerd onder Buitendienst > Configuratie. Afhankelijkheid van `fieldservice_release`.

## Technische gegevens

- Technische naam: `fieldservice_size`
- Versie: 18.0.1.0.0
- Hangt af van: `fieldservice`, `uom`
- Menu's:
  - Buitendienst > Configuratie > Sizes

### Toegangsrechten (L = lezen, S = schrijven, A = aanmaken, V = verwijderen)

| Model | Groep | L | S | A | V |
|---|---|---|---|---|---|
| `fsm.size` | Buitendienst / Gebruiker | ja | - | - | - |
| `fsm.size` | Buitendienst / Manager | ja | ja | ja | ja |
| `fsm.location.size` | Buitendienst / Gebruiker | ja | - | - | - |
| `fsm.location.size` | Buitendienst / Dispatcher | ja | ja | ja | ja |
