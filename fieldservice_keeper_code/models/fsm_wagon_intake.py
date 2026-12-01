# Copyright 2026 TI-Consulting
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
from odoo import api, fields, models

from odoo.addons.fieldservice_dossier_wagon_intake.models.inspection import (
    OPEN_STATES,
)


class FsmWagonIntake(models.Model):
    _inherit = "fsm.wagon.intake"

    keeper_code_id = fields.Many2one(
        "fsm.keeper.code", string="Keeper code",
        compute="_compute_keeper_code_id", inverse="_inverse_keeper_code_id",
        store=True, readonly=False,
        domain="[('partner_id', '=', keeper_id)] if keeper_id else []",
        help="Synchronised with the wagon's keeper code. Choosing a code "
        "fills in the keeper.",
    )

    @api.depends(
        "state", "equipment_id.keeper_code_id", "equipment_id.managed_by_id",
    )
    def _compute_keeper_code_id(self):
        # Like the keeper: the wagon is the source while the report is open,
        # completed reports keep the code they were recorded with.
        for report in self:
            code = report.keeper_code_id
            if report.state in OPEN_STATES:
                keeper = report.equipment_id.managed_by_id or report.keeper_id
                if report.equipment_id.keeper_code_id:
                    code = report.equipment_id.keeper_code_id
                elif code and code.partner_id != keeper:
                    code = False
            report.keeper_code_id = code

    def _inverse_keeper_code_id(self):
        for report in self:
            code = report.keeper_code_id
            equipment = report.equipment_id
            if report.state in OPEN_STATES and equipment and code \
                    and equipment.keeper_code_id != code:
                equipment.write({
                    "keeper_code_id": code.id,
                    "managed_by_id": code.partner_id.id,
                })

    @api.onchange("keeper_code_id")
    def _onchange_keeper_code_id(self):
        for report in self:
            if report.keeper_code_id:
                report.keeper_id = report.keeper_code_id.partner_id

    @api.onchange("keeper_id")
    def _onchange_keeper_id_code(self):
        for report in self:
            code = report.keeper_code_id
            if code and code.partner_id != report.keeper_id:
                report.keeper_code_id = False

    def write(self, vals):
        # A code typed without a keeper (e.g. by an import) sets the keeper.
        if vals.get("keeper_code_id") and "keeper_id" not in vals:
            code = self.env["fsm.keeper.code"].browse(vals["keeper_code_id"])
            vals = dict(vals, keeper_id=code.partner_id.id)
        return super().write(vals)
