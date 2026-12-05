# Copyright 2026 TI-Consulting
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
from odoo import _, api, fields, models
from odoo.exceptions import UserError

JNS_CODE = "JNS"


class FsmDossierInspection(models.Model):
    _inherit = "fsm.dossier.inspection"

    is_jns_check = fields.Boolean(
        string="Is JNS check", compute="_compute_is_jns_check",
    )
    jns_form_id = fields.Many2one(
        "fsm.jns.form", string="JNS layout",
        compute="_compute_jns_form_id", store=True, readonly=False,
        ondelete="set null",
        help="Layout used for the print preview of the JNS check: the RSN "
        "form or the form of the customer.",
    )
    jns_check_id = fields.Many2one(
        "fsm.jns.check", string="JNS check", compute="_compute_jns_check_id",
    )

    @api.depends("type_id", "type_id.code")
    def _compute_is_jns_check(self):
        jns_type = self.env.ref(
            "fieldservice_jns_check.inspection_type_jns", raise_if_not_found=False,
        )
        for line in self:
            line.is_jns_check = bool(line.type_id) and (
                line.type_id == jns_type
                or (line.type_id.code or "").strip().upper() == JNS_CODE
            )

    @api.depends(
        "type_id", "type_id.code", "dossier_id.customer_id",
        "dossier_id.equipment_id",
    )
    def _compute_jns_form_id(self):
        Form = self.env["fsm.jns.form"]
        for line in self:
            if not line.is_jns_check:
                line.jns_form_id = False
            elif not line.jns_form_id:
                equipment = line.dossier_id.equipment_id
                line.jns_form_id = Form._find_for_partners(
                    line.dossier_id.customer_id
                    | equipment.managed_by_id
                    | equipment.owned_by_id
                )

    @api.depends("type_id", "order_id.jns_check_ids.state")
    def _compute_jns_check_id(self):
        for line in self:
            line.jns_check_id = line.order_id.jns_check_ids.filtered(
                lambda c: c.state != "replaced"
            )[:1] if line.is_jns_check else False

    def action_open_jns_check(self):
        """'JNS check' on the dossier line opens the record of its work order."""
        self.ensure_one()
        if not self.is_jns_check:
            raise UserError(_("This form is only for the JNS check."))
        if not self.order_id:
            raise UserError(_(
                "First link a work order to the %s line (use the + button). "
                "The JNS check is saved on that work order.",
                self.type_id.name,
            ))
        return self.order_id.action_open_jns_check()

    def action_print_jns_check(self):
        """Print preview of the JNS check in the layout chosen on the line."""
        self.ensure_one()
        check = self.jns_check_id
        if not check:
            raise UserError(_(
                "There is no JNS check yet. Click 'JNS check' to enter it first."
            ))
        return check.action_print_preview()
