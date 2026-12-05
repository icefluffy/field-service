# Gebieden

`base_territory` · OCA-module (afhankelijkheid, standaard)

[Terug naar de inhoud](../README.md)

OCA-module die gebieden, filialen, districten en regio's toevoegt (Instellingen > Gebruikers & bedrijven). Verplichte afhankelijkheid van `fieldservice`; RSN gebruikt de gebieden niet actief.

## Rechten

Beheer via Instellingen (Beheer / Instellingen) of de groep Gebieden beheren.

## Technische gegevens

- Technische naam: `base_territory`
- Versie: 18.0.1.0.1
- Hangt af van: `base`
- Menu's:
  - Instellingen > Gebruikers & bedrijven > Gebieden
  - Instellingen > Gebruikers & bedrijven > Filialen
  - Instellingen > Gebruikers & bedrijven > Districten
  - Instellingen > Gebruikers & bedrijven > Regio's

### Toegangsrechten (L = lezen, S = schrijven, A = aanmaken, V = verwijderen)

| Model | Groep | L | S | A | V |
|---|---|---|---|---|---|
| `res.territory` | Interne gebruiker | ja | ja | ja | ja |
| `res.branch` | Interne gebruiker | ja | ja | ja | ja |
| `res.district` | Interne gebruiker | ja | ja | ja | ja |
| `res.region` | Interne gebruiker | ja | ja | ja | ja |
