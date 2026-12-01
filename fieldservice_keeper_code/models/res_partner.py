# Copyright 2026 TI-Consulting
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
from odoo import fields, models


class ResPartner(models.Model):
    _inherit = "res.partner"

    keeper_code_ids = fields.One2many(
        "fsm.keeper.code", "partner_id", string="Keeper codes",
    )
