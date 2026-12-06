# Menu's verbergen per groep

`base_menu_visibility_restriction` · OCA-module (server-ux, kopie in de RSN-fork)

[Terug naar de inhoud](../README.md)

Voegt op elk menu-item het veld **Uitgesloten groepen** toe. Een gebruiker in één van die groepen ziet het menu niet, ook als hij er wel rechten op heeft. De module verandert geen toegangsrechten.

## Gebruik bij RSN

- `fieldservice_technician` gebruikt dit veld om apps te verbergen voor de groep Technieker (beperkt menu).
- Instellen of nakijken: ontwikkelaarsmodus, Instellingen > Technisch > Menu-items > menu > Uitgesloten groepen.

## Technische gegevens

- Technische naam: `base_menu_visibility_restriction`
- Versie: 18.0.1.0.0 (OCA server-ux, branch 18.0), gekopieerd in icefluffy/field-service zodat RSN ze kan aanpassen
- Hangt af van: `base`
- Bron: https://github.com/OCA/server-ux/tree/18.0/base_menu_visibility_restriction
