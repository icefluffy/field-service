# Copyright 2026 TI-Consulting
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
from odoo import _, api, fields, models
from odoo.exceptions import UserError


class FsmDossierInspection(models.Model):
    _inherit = "fsm.dossier.inspection"

    wheelset_report_id = fields.Many2one(
        "fsm.wheelset.report", string="Wheelset record",
        compute="_compute_wheelset_report_id",
    )

    @api.depends("is_wheelset_report", "order_id.wheelset_report_ids.state")
    def _compute_wheelset_report_id(self):
        for line in self:
            line.wheelset_report_id = line.is_wheelset_report and (
                line.order_id.wheelset_report_ids.filtered(
                    lambda r: r.state != "replaced"
                )[:1]
            )

    @api.depends("type_id", "type_id.code")
    def _compute_is_wheelset_report(self):
        """Also recognise a wheelset type created by hand with code WSR."""
        res = super()._compute_is_wheelset_report()
        for line in self:
            if not line.is_wheelset_report:
                line.is_wheelset_report = (
                    (line.type_id.code or "").strip().upper() == "WSR"
                )
        return res

    def action_open_wheelsets(self):
        """'Input wheelsets' on the dossier opens the record of its work order."""
        self.ensure_one()
        if not self.is_wheelset_report:
            raise UserError(_("This form is only for Opname Wielstellen."))
        if not self.order_id:
            raise UserError(_(
                "First link a work order to the %s line (use the + button). "
                "The wheelset record is saved on that work order.",
                self.type_id.name,
            ))
        return self.order_id.action_open_wheelset_report()

    def action_print_wheelset_report(self):
        """Print preview of the wheelset record of this line."""
        self.ensure_one()
        if not self.wheelset_report_id:
            raise UserError(_(
                "There is no wheelset record yet. Click 'Input wheelsets' to "
                "enter it first."
            ))
        return self.wheelset_report_id.action_print_preview()
