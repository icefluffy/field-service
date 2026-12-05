# Copyright 2026 TI-Consulting
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
from odoo import _, api, fields, models
from odoo.exceptions import UserError

BRAKE_TEST_CODE = "RT"


class FsmDossierInspection(models.Model):
    _inherit = "fsm.dossier.inspection"

    is_brake_test = fields.Boolean(
        string="Is brake test", compute="_compute_is_brake_test",
    )
    brake_test_form_id = fields.Many2one(
        "fsm.brake.test.form", string="Brake test protocol",
        compute="_compute_brake_test_form_id", store=True, readonly=False,
        ondelete="set null",
        help="Layout used for the print of the brake test.",
    )
    brake_test_id = fields.Many2one(
        "fsm.brake.test", string="Brake test", compute="_compute_brake_test_id",
    )

    @api.depends("type_id", "type_id.code")
    def _compute_is_brake_test(self):
        rt_type = self.env.ref(
            "fieldservice_brake_test.inspection_type_brake_test",
            raise_if_not_found=False,
        )
        for line in self:
            line.is_brake_test = bool(line.type_id) and (
                line.type_id == rt_type
                or (line.type_id.code or "").strip().upper() == BRAKE_TEST_CODE
            )

    @api.depends("type_id", "type_id.code")
    def _compute_brake_test_form_id(self):
        Form = self.env["fsm.brake.test.form"]
        for line in self:
            if not line.is_brake_test:
                line.brake_test_form_id = False
            elif not line.brake_test_form_id:
                line.brake_test_form_id = Form._get_default()

    @api.depends("type_id", "order_id.brake_test_ids.state")
    def _compute_brake_test_id(self):
        for line in self:
            line.brake_test_id = line.order_id.brake_test_ids.filtered(
                lambda t: t.state != "replaced"
            )[:1] if line.is_brake_test else False

    def action_open_brake_test(self):
        """'Brake test' on the dossier line opens the record of its work order."""
        self.ensure_one()
        if not self.is_brake_test:
            raise UserError(_("This form is only for the brake test."))
        if not self.order_id:
            raise UserError(_(
                "First link a work order to the %s line (use the + button). "
                "The brake test is saved on that work order.",
                self.type_id.name,
            ))
        return self.order_id.action_open_brake_test()

    def action_print_brake_test(self):
        self.ensure_one()
        test = self.brake_test_id
        if not test:
            raise UserError(_(
                "There is no brake test yet. Click 'Brake test' to enter it first."
            ))
        return test.action_print_preview()
