# Copyright 2026 TI-Consulting
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
from odoo import api, fields, models


def normalize_code(code):
    """' gatxd ' -> 'GATXD'."""
    return (code or "").strip().upper()


class FsmKeeperCode(models.Model):
    """A keeper code (e.g. the VKM on the wagon), always of one keeper.

    A keeper can have several codes; a code belongs to exactly one keeper.
    """

    _name = "fsm.keeper.code"
    _description = "Keeper code"
    _order = "name"
    _rec_names_search = ["name", "partner_id.name"]

    name = fields.Char(string="Keeper code", required=True, index=True)
    partner_id = fields.Many2one(
        "res.partner", string="Keeper", required=True, index=True,
        ondelete="restrict",
    )
    active = fields.Boolean(default=True)
    note = fields.Char(string="Note")

    _sql_constraints = [
        ("name_uniq", "unique(name)", "This keeper code already exists."),
    ]

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if "name" in vals:
                vals["name"] = normalize_code(vals["name"])
        return super().create(vals_list)

    def write(self, vals):
        if "name" in vals:
            vals = dict(vals, name=normalize_code(vals["name"]))
        return super().write(vals)
