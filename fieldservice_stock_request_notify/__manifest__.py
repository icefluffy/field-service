# Copyright 2026 TI-Consulting
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
{
    "name": "Field Service - Stock Request Notifications",
    "summary": "Notify the warehouse, dossier and client order coordinators "
    "when material is requested on a work order",
    "version": "18.0.1.0.0",
    "category": "Field Service",
    "author": "Icefluffy, TI-Consulting",
    "website": "https://github.com/icefluffy/field-service",
    "license": "AGPL-3",
    "depends": [
        "mail",
        "fieldservice_stock_request",
        "fieldservice_client_order",
    ],
    "data": [
        "data/mail_data.xml",
        "views/stock_warehouse_views.xml",
    ],
    "installable": True,
}
