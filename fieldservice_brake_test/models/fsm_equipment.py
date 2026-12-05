# Copyright 2026 TI-Consulting
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
from odoo import fields, models


class FSMEquipment(models.Model):
    _inherit = "fsm.equipment"

    brake_test_ids = fields.One2many(
        "fsm.brake.test", "equipment_id", string="Brake tests",
    )
