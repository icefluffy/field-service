# Verkooporder vanuit buitendienst

`fieldservice_sale_order_create_wizard` · RSN-module (aangepast of ontwikkeld voor RSN)

[Terug naar de inhoud](../README.md)

Knop **Create Sale Order** in de kanbanweergave van de buitendienst. Een wizard vraagt klant en verkooporderlijnen; na **Create** wordt de verkooporder aangemaakt met klant en locatie, automatisch bevestigd, en de werkorder gemaakt.

Let op: de module geeft gebruikers met Buitendienst / Gebruiker en Gebruiker (alleen eigen documenten) het recht om via deze wizard werkorders en verkooporders te maken, en plant routes zonder controle van de dag.

## Technische gegevens

- Technische naam: `fieldservice_sale_order_create_wizard`
- Versie: 18.0.1.0.3
- Hangt af van: `fieldservice_sale_stock_route`

### Toegangsrechten (L = lezen, S = schrijven, A = aanmaken, V = verwijderen)

| Model | Groep | L | S | A | V |
|---|---|---|---|---|---|
| `fsm.create.so.wizard` | Buitendienst / Gebruiker (alleen eigen documenten) | ja | ja | ja | - |
| `fsm.order` | Buitendienst / Gebruiker (alleen eigen documenten) | ja | ja | ja | ja |
| `fsm.create.so.wizard.line` | Buitendienst / Gebruiker (alleen eigen documenten) | ja | ja | ja | - |
