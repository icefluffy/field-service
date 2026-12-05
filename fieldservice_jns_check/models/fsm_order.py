# Copyright 2026 TI-Consulting
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
from odoo import _, api, fields, models
from odoo.exceptions import UserError


class FSMOrder(models.Model):
    _inherit = "fsm.order"

    jns_check_ids = fields.One2many(
        "fsm.jns.check", "order_id", string="JNS checks",
    )
    jns_check_count = fields.Integer(compute="_compute_jns_check_count")
    has_jns_line = fields.Boolean(
        string="Has JNS line", compute="_compute_jns_check_count",
    )
    jns_check_state = fields.Selection(
        [("none", "Not started"), ("open", "Open"), ("done", "Completed")],
        string="JNS check status", compute="_compute_jns_check_count",
    )

    @api.depends("jns_check_ids.state", "inspection_ids.type_id")
    def _compute_jns_check_count(self):
        for order in self:
            order.jns_check_count = len(order.jns_check_ids)
            order.has_jns_line = bool(
                order.inspection_ids.filtered("is_jns_check")
            ) or bool(order.jns_check_ids)
            active = order.jns_check_ids.filtered(
                lambda r: r.state != "replaced"
            )[:1]
            order.jns_check_state = (
                "done" if active.state == "done"
                else "open" if active else "none"
            )

    def action_open_jns_check(self):
        """Open the active JNS check of this work order, or create it."""
        self.ensure_one()
        check = self.jns_check_ids.filtered(lambda r: r.state != "replaced")[:1]
        if not check:
            if self.dossier_id.state in ("closed", "cancelled"):
                raise UserError(_(
                    "Dossier %s is closed or cancelled.", self.dossier_id.name,
                ))
            Check = self.env["fsm.jns.check"]
            check = Check.with_context(jns_check_workflow=True).create(
                Check._prepare_from_order(self)
            )
            check = check.with_context(jns_check_workflow=False)
        return check._get_form_action()

    def action_view_jns_checks(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("JNS checks"),
            "res_model": "fsm.jns.check",
            "view_mode": "list,form",
            "domain": [("order_id", "=", self.id)],
            "context": {"create": False},
        }
