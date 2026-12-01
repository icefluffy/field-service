# Copyright 2026 TI-Consulting
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class FsmEquipment(models.Model):
    _inherit = "fsm.equipment"

    keeper_code_id = fields.Many2one(
        "fsm.keeper.code", string="Keeper code", ondelete="restrict",
        domain="[('partner_id', '=', managed_by_id)] if managed_by_id else []",
        help="Choosing a code fills in Managed By with its keeper.",
    )

    @api.onchange("keeper_code_id")
    def _onchange_keeper_code_id(self):
        for equipment in self:
            if equipment.keeper_code_id:
                equipment.managed_by_id = equipment.keeper_code_id.partner_id

    @api.onchange("managed_by_id")
    def _onchange_managed_by_keeper_code(self):
        for equipment in self:
            code = equipment.keeper_code_id
            if code and code.partner_id != equipment.managed_by_id:
                equipment.keeper_code_id = False

    @api.model
    def _keeper_code_vals(self, vals):
        """A code without a keeper in the same write sets the keeper."""
        if vals.get("keeper_code_id") and "managed_by_id" not in vals:
            code = self.env["fsm.keeper.code"].browse(vals["keeper_code_id"])
            vals = dict(vals, managed_by_id=code.partner_id.id)
        return vals

    @api.model_create_multi
    def create(self, vals_list):
        return super().create([self._keeper_code_vals(v) for v in vals_list])

    def write(self, vals):
        vals = self._keeper_code_vals(vals)
        if "managed_by_id" in vals and "keeper_code_id" not in vals:
            # Another keeper: a code of the old keeper no longer applies.
            new_keeper = vals["managed_by_id"] or False
            stale = self.filtered(
                lambda e: e.keeper_code_id
                and e.keeper_code_id.partner_id.id != new_keeper
            )
            if stale:
                super(FsmEquipment, stale).write(dict(vals, keeper_code_id=False))
                rest = self - stale
                return super(FsmEquipment, rest).write(vals) if rest else True
        return super().write(vals)

    @api.constrains("keeper_code_id", "managed_by_id")
    def _check_keeper_code(self):
        for equipment in self:
            code = equipment.keeper_code_id
            if code and code.partner_id != equipment.managed_by_id:
                raise ValidationError(_(
                    "Keeper code %(code)s belongs to %(keeper)s, not to "
                    "%(managed)s.",
                    code=code.name, keeper=code.partner_id.display_name,
                    managed=equipment.managed_by_id.display_name or "-",
                ))
