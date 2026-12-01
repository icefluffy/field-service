# Field Service - Keeper codes

Keeper codes (e.g. the vehicle keeper marking on the wagon) for RSN's wagons.

- A keeper (contact) can have several codes; each code belongs to exactly one keeper.
  Codes are kept in capitals and are unique.
- Manage them under Field Service > Master Data > Keeper codes, on the keeper's contact
  (tab "Keeper codes") or by creating one from a wagon or inbound inspection.
- Wagon: "Keeper code" under Managed By. Choosing a code fills in Managed By; with a
  keeper already chosen, the list shows only that keeper's codes. Changing the keeper
  clears a code of the old keeper.
- Inbound inspection: "Keeper code" above Keeper, shared with the wagon like the keeper.
  Choosing a code fills in the keeper; choosing the keeper first filters the codes.
  Completed inspections keep the code they were recorded with. The code is optional.

Depends on fieldservice and fieldservice_dossier_wagon_intake. Install once from Apps.
