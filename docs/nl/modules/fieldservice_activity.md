# Activiteiten

`fieldservice_activity` · OCA-module (afhankelijkheid, standaard)

[Terug naar de inhoud](../README.md)

Activiteiten zijn de stappen die op een werkorder uitgevoerd moeten worden (tabblad Activiteiten), bv. 'Remblokken vervangen'. Ze komen uit het sjabloon of worden manueel toegevoegd.

## Werking

- Per activiteit: naam, verplicht, referentie, product (factureerbaar), hoeveelheid, status Te doen / Voltooid / Geannuleerd.
- **Voltooien** zet de activiteit op Voltooid met tijdstip en gebruiker. Heeft de activiteit een product, dan wordt automatisch een urenregel op de werkorder gemaakt voor de toegewezen medewerker (hoeveelheid groter dan nul).
- Verplichte activiteiten moeten voltooid of geannuleerd zijn voordat de werkorder voltooid kan worden.
- Na de boekhoudkundige bevestiging (status Bevestigd, Volledig gefactureerd of Niets gefactureerd) kan geen factureerbare activiteit meer worden toegevoegd.

## Voorwaarden

- De werkorder moet een toegewezen medewerker hebben.
- Die medewerker moet naar precies één actieve werknemer in het bedrijf van de werkorder leiden (via de werknemer van de medewerker, of via zijn gebruiker).

## Rechten

Buitendienst / Gebruiker voor de werkorder. Voor de urenregel: de werknemer en gebruiker moeten correct gekoppeld zijn; zie ook Urenstaten in Rollen en rechten.

## Technische gegevens

- Technische naam: `fieldservice_activity`
- Versie: 18.0.1.1.2
- Hangt af van: `fieldservice`, `fieldservice_sale`, `fieldservice_isp_account`

### Toegangsrechten (L = lezen, S = schrijven, A = aanmaken, V = verwijderen)

| Model | Groep | L | S | A | V |
|---|---|---|---|---|---|
| `fsm.activity` | Buitendienst / Gebruiker | ja | ja | ja | - |
| `fsm.activity` | Buitendienst / Manager | ja | ja | ja | ja |
