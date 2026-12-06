RSN: settings for technicians.

- Group **Technician (restricted menu)**: hides the apps a technician does
  not use (Apps, Contacts, CRM, Dossiers with client orders, Purchase, Link
  Tracker, Project, Repairs, Sales, Stock Requests). Only the menus are
  hidden; rights and the forms on the work order are unchanged. Uses
  ``base_menu_visibility_restriction`` (Excluded Groups on menus).
- Field Service users can create work orders. A user who is not dispatcher
  or manager is filled in as the worker of the work order he creates.
- Only dispatchers and managers can delete work orders.
