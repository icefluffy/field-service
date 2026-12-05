# Copyright 2026 TI-Consulting
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
{
    "name": "Field Service - Remtest",
    "summary": "Basic brake test protocol (FG04-01_03-03.01, after VPI 07 Annex 13) "
    "per work order, with measurements, validation and print",
    "version": "18.0.1.1.0",
    "category": "Field Service",
    "author": "Icefluffy, TI-Consulting",
    "website": "https://github.com/icefluffy/field-service",
    "license": "AGPL-3",
    "depends": [
        "fieldservice_dossier",
        "fieldservice_equipment_stock",
    ],
    "data": [
        "security/security.xml",
        "security/ir.model.access.csv",
        "data/sequence.xml",
        "data/inspection_type.xml",
        "data/brake_test_type_data.xml",
        "data/brake_test_work_data.xml",
        "data/brake_test_measure_data.xml",
        "report/brake_test_reports.xml",
        "report/brake_test_report_rsn.xml",
        "data/brake_test_form_data.xml",
        "wizards/brake_test_reject_views.xml",
        "views/brake_test_config_views.xml",
        "views/brake_test_views.xml",
        "views/fsm_dossier_views.xml",
        "views/fsm_order_views.xml",
        "views/fsm_equipment_views.xml",
        "views/menus.xml",
    ],
    "assets": {
        "web.assets_backend": [
            "fieldservice_brake_test/static/src/result_buttons/*",
        ],
    },
    "installable": True,
    "application": False,
}
