# Copyright 2026 TI-Consulting
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
{
    "name": "Field Service - Keeper codes",
    "summary": "Keeper codes per keeper, on the wagon and the inbound inspection",
    "version": "18.0.1.0.0",
    "category": "Field Service",
    "author": "Icefluffy, TI-Consulting",
    "website": "https://github.com/icefluffy/field-service",
    "license": "AGPL-3",
    "depends": [
        "fieldservice",
        "fieldservice_dossier_wagon_intake",
    ],
    "data": [
        "security/ir.model.access.csv",
        "views/fsm_keeper_code_views.xml",
        "views/res_partner_views.xml",
        "views/fsm_equipment_views.xml",
        "views/fsm_wagon_intake_views.xml",
    ],
    "installable": True,
    "application": False,
}
