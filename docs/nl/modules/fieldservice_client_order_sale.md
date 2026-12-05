# Offertes per klantorder

`fieldservice_client_order_sale` · RSN-module (aangepast of ontwikkeld voor RSN)

[Terug naar de inhoud](../README.md)

Offertes (Odoo Verkoop) per klantorder of per dossier.

- **Nieuwe offerte** op een klantorder: één offerte voor de hele aanvraag, met de klantreferentie en een sectie per dossier (dossier - wagon).
- **Nieuwe offerte** op een dossier: een offerte voor die ene wagon (ook gekoppeld aan de klantorder).
- Offertesjablonen (Verkoop > Configuratie > Offertesjablonen): de sjabloonlijnen worden onder elke wagonsectie herhaald.
- **Terug naar offerte** op een bevestigde gekoppelde offerte zet ze terug naar offerte om te wijzigen.
- De klantorder toont het totaal van de bevestigde offertes.
- Gekoppelde offertes worden **niet vanuit Verkoop gefactureerd**: de facturatie gebeurt vanuit klantorder of dossier, op basis van voltooide werkorders. Zo wordt niets dubbel gefactureerd.

## Rechten

Nieuwe offerte: Verkoop / Gebruiker: alleen eigen documenten (of hoger).

## Technische gegevens

- Technische naam: `fieldservice_client_order_sale`
- Versie: 18.0.1.2.1
- Hangt af van: `fieldservice_client_order`, `sale_management`
