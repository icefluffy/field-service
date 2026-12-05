# Copyright 2026 TI-Consulting
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
from odoo import fields, models


class FsmBrakeTestReject(models.TransientModel):
    _name = "fsm.brake.test.reject"
    _description = "Reject brake test"

    test_id = fields.Many2one("fsm.brake.test", required=True, ondelete="cascade")
    reason = fields.Text(required=True)

    def action_reject(self):
        self.ensure_one()
        self.test_id._reject(self.reason)
        return {"type": "ir.actions.act_window_close"}
