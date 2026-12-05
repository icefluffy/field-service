# Copyright 2026 TI-Consulting
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
{
    "name": "Field Service - JNS-controle",
    "summary": "JNS wheelset check (FG04-01_03-01.03, JNS Gotthard / Broken Wheels) "
    "per work order, printed in the RSN or customer layout",
    "version": "18.0.1.0.0",
    "category": "Field Service",
    "author": "Icefluffy, TI-Consulting",
    "website": "https://github.com/icefluffy/field-service",
    "license": "AGPL-3",
    "depends": [
        "fieldservice_dossier",
        "fieldservice_damage_codes",
        "fieldservice_equipment_stock",
    ],
    "data": [
        "security/ir.model.access.csv",
        "security/security.xml",
        "data/sequence.xml",
        "data/inspection_type.xml",
        "data/jns_reason_data.xml",
        "data/jns_damage_type_data.xml",
        "report/jns_reports.xml",
        "report/jns_report_rsn.xml",
        "report/jns_report_lineas.xml",
        "report/jns_report_iswi.xml",
        "report/jns_report_mii.xml",
        "report/jns_report_hupac.xml",
        "data/jns_form_data.xml",
        "views/jns_config_views.xml",
        "views/jns_check_views.xml",
        "views/fsm_dossier_views.xml",
        "views/fsm_order_views.xml",
        "views/menus.xml",
    ],
    "installable": True,
    "application": False,
}
