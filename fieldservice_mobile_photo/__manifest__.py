# Copyright 2026 TI-Consulting
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
{
    "name": "Field Service Mobile Photo",
    "version": "18.0.1.0.1",
    "author": "Icefluffy, TI-Consulting",
    "website": "https://github.com/icefluffy/field-service",
    "category": "Field Service",
    "summary": "Take photo and Choose photos buttons under Solution on phones and tablets",
    "license": "AGPL-3",
    "depends": [
        "web",
        "fieldservice",
        "fieldservice_locomotive_mobile",
        "fieldservice_print_workorder",
    ],
    "assets": {
        "web.assets_backend": [
            "fieldservice_mobile_photo/static/src/mobile_photo.js",
            "fieldservice_mobile_photo/static/src/mobile_photo.xml",
            "fieldservice_mobile_photo/static/src/mobile_photo.scss",
        ],
    },
    "installable": True,
    "application": False,
}
