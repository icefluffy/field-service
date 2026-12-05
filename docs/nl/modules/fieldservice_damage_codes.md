# Motief codes (schadecodes)

`fieldservice_damage_codes` · RSN-module (aangepast of ontwikkeld voor RSN)

[Terug naar de inhoud](../README.md)

Keuzelijst met schadecodes (motief codes) voor wagons (W) en locomotieven (L), vertaald. Gebruikt op de werkorder (veld Motief codes), in de Opname wielstellen en de JNS-controle.

## Beheer

Menu **Motief codes** (hoofdmenu) is alleen zichtbaar voor Beheer / Instellingen. Gebruikers met Buitendienst / Gebruiker kunnen de codes alleen lezen en kiezen.

## Technische gegevens

- Technische naam: `fieldservice_damage_codes`
- Versie: 18.0.1.0.2
- Hangt af van: `fieldservice`
- Menu's:
  - Motief codes (alleen voor: Beheer / Instellingen)

### Toegangsrechten (L = lezen, S = schrijven, A = aanmaken, V = verwijderen)

| Model | Groep | L | S | A | V |
|---|---|---|---|---|---|
| `fsm.code` | Buitendienst / Gebruiker | ja | - | - | - |
| `fsm.code` | Beheer / Instellingen | ja | ja | ja | ja |
