# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, models

# Top-level menus (apps) hidden for the group Technician (restricted menu).
TECHNICIAN_HIDDEN_MENUS = [
    "base.menu_management",  # Apps
    "contacts.menu_contacts",  # Contacts
    "crm.crm_menu_root",  # CRM
    "fieldservice_dossier.menu_fsm_dossier_root",  # Dossiers (+ client orders)
    "purchase.menu_purchase_root",  # Purchase
    "utm.menu_link_tracker_root",  # Link Tracker
    "project.menu_main_pm",  # Project
    "repair.menu_repair_order",  # Repairs
    "sale.sale_menu_root",  # Sales
    "stock_request.menu_stock_request_root",  # Stock Requests
]


class ResGroups(models.Model):
    _inherit = "res.groups"

    @api.model
    def _fsm_technician_apply_menu_exclusions(self):
        group = self.env.ref("fieldservice_technician.group_fsm_technician")
        for xmlid in TECHNICIAN_HIDDEN_MENUS:
            menu = self.env.ref(xmlid, raise_if_not_found=False)
            if menu and menu._name == "ir.ui.menu" and group not in menu.excluded_group_ids:
                menu.sudo().excluded_group_ids = [(4, group.id)]
