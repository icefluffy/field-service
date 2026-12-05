# Copyright 2026 TI-Consulting
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
from odoo import _, api, fields, models
from odoo.exceptions import UserError


class FSMOrder(models.Model):
    _inherit = "fsm.order"

    brake_test_ids = fields.One2many(
        "fsm.brake.test", "order_id", string="Brake tests",
    )
    brake_test_count = fields.Integer(compute="_compute_brake_test_state")
    has_brake_line = fields.Boolean(
        string="Has brake test line", compute="_compute_brake_test_state",
    )
    brake_test_state = fields.Selection(
        [("none", "Not started"), ("open", "Open"), ("done", "Completed")],
        string="Brake test status", compute="_compute_brake_test_state",
    )

    @api.depends("brake_test_ids.state", "inspection_ids.type_id")
    def _compute_brake_test_state(self):
        for order in self:
            order.brake_test_count = len(order.brake_test_ids)
            order.has_brake_line = bool(
                order.inspection_ids.filtered("is_brake_test")
            ) or bool(order.brake_test_ids)
            active = order.brake_test_ids.filtered(
                lambda r: r.state != "replaced"
            )[:1]
            # Green as soon as the technician completed it (waiting for
            # validation counts as done for the technician).
            order.brake_test_state = (
                "done" if active.state in ("done", "validated")
                else "open" if active else "none"
            )

    def action_open_brake_test(self):
        """Open the active brake test of this work order, or create it."""
        self.ensure_one()
        test = self.brake_test_ids.filtered(lambda r: r.state != "replaced")[:1]
        if not test:
            if self.dossier_id.state in ("closed", "cancelled"):
                raise UserError(_(
                    "Dossier %s is closed or cancelled.", self.dossier_id.name,
                ))
            Test = self.env["fsm.brake.test"]
            test = Test.with_context(brake_test_workflow=True).create(
                Test._prepare_from_order(self)
            )
            test = test.with_context(brake_test_workflow=False)
        return test._get_form_action()

    def action_view_brake_tests(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Brake tests"),
            "res_model": "fsm.brake.test",
            "view_mode": "list,form",
            "domain": [("order_id", "=", self.id)],
            "context": {"create": False},
        }
