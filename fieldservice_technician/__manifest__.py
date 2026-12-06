# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
{
    "name": "Field Service - Technician",
    "summary": "Restricted menu for technicians, own work orders, no delete",
    "version": "18.0.1.0.0",
    "category": "Field Service",
    "author": "RSN",
    "website": "https://github.com/icefluffy/field-service",
    "license": "AGPL-3",
    "depends": [
        "fieldservice",
        "base_menu_visibility_restriction",
    ],
    "data": [
        "security/security.xml",
        "security/ir.model.access.csv",
        "data/menu_exclusions.xml",
    ],
    "installable": True,
}
