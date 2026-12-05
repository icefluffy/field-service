# Copyright 2026 TI-Consulting
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
"""Brake test: digital version of paper form FG04-01_03-03.01
"Remtestprotocol volgens VPI" (after VPI 07 Annex 13).

One record per work order. The technician fills it in and completes it;
a person in the group "Brake test validator" then validates or rejects it.
The dossier line is only done after the validation.
"""

from odoo import Command, _, api, fields, models
from odoo.exceptions import UserError, ValidationError
from odoo.tools import float_compare

from odoo.addons.fieldservice_equipment_stock.models.wagon_properties import (
    convert_value,
)

OPEN_STATES = ("draft", "progress")
LOCKED_STATES = ("done", "validated", "replaced")
RESULTS = [("ok", "OK"), ("not_ok", "Not OK")]
WORK_RESULTS = RESULTS + [("not_done", "Not done (mobile)")]
VALIDATOR_GROUP = "fieldservice_brake_test.group_brake_test_validator"

# Test field -> wagon key (see fieldservice_equipment_stock): kept on the
# wagon's serial number and shared with the other forms.
WAGON_FIELDS = {
    "uic": "uic_code",
    "brake_inscription": "brake_inscription",
}

# Workflow fields: only set by the buttons, never by normal edits.
WORKFLOW_FIELDS = {
    "state", "completed_by_id", "completed_at", "validated_by_id",
    "validated_at", "replaces_id", "order_id", "equipment_id", "lot_id",
}
# Fields that may still change on a locked record.
ALWAYS_EDITABLE = {"form_id"}


def _fmt(value):
    """5.0 -> '5', 4.85 -> '4.85', 0 -> ''."""
    if not value:
        return ""
    return ("%.3f" % value).rstrip("0").rstrip(".")


class FsmBrakeTest(models.Model):
    _name = "fsm.brake.test"
    _description = "Brake test"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "date desc, id desc"

    name = fields.Char(
        string="Reference", required=True, readonly=True, copy=False,
        default=lambda self: _("New"),
    )
    state = fields.Selection(
        [
            ("draft", "Not started"),
            ("progress", "In progress"),
            ("done", "To validate"),
            ("validated", "Validated"),
            ("replaced", "Replaced"),
        ],
        default="draft", required=True, readonly=True, copy=False, tracking=True,
    )
    # --- links ------------------------------------------------------------
    order_id = fields.Many2one(
        "fsm.order", string="Work Order", required=True, readonly=True,
        ondelete="restrict", index=True, copy=False,
    )
    dossier_id = fields.Many2one(
        related="order_id.dossier_id", store=True, string="Dossier",
    )
    inspection_id = fields.Many2one(
        "fsm.dossier.inspection", string="Dossier inspection line",
        compute="_compute_inspection_id", store=True,
    )
    equipment_id = fields.Many2one(
        "fsm.equipment", string="Wagon", required=True, readonly=True,
        ondelete="restrict", index=True, copy=False,
    )
    lot_id = fields.Many2one(
        "stock.lot", string="EVN/UIC serial number", readonly=True,
        ondelete="restrict", index=True, copy=False,
    )
    company_id = fields.Many2one(
        "res.company", required=True, readonly=True, index=True,
        default=lambda self: self.env.company,
    )
    replaces_id = fields.Many2one(
        "fsm.brake.test", string="Replaces", readonly=True,
        ondelete="restrict", copy=False,
    )
    replaced_by_id = fields.Many2one(
        "fsm.brake.test", string="Replaced by", compute="_compute_replaced_by_id",
    )
    form_id = fields.Many2one(
        "fsm.brake.test.form", string="Print layout",
        compute="_compute_form_id", inverse="_inverse_form_id",
        store=True, readonly=False, ondelete="restrict",
    )
    # --- header -----------------------------------------------------------
    wagon_number = fields.Char(string="Wagon number")
    keeper_marking = fields.Char(
        string="Keeper marking", help="Keeper / ECM marking on the wagon, e.g. D-VTG.",
    )
    customer_reference = fields.Char(
        string="Customer order reference",
        help="Order reference of the customer for the repair of the wagon, "
        "if any. Proposed from the dossier.",
    )
    date = fields.Date(
        string="Date performed",
        help="Left empty, it is set to the day the test is completed.",
    )
    uic = fields.Char(
        string="UIC code", compute="_compute_wagon_data",
        inverse="_inverse_wagon_data", store=True, readonly=False,
        help="Wagon type, e.g. Sgns. Shared with the wagon and its other forms.",
    )
    brake_inscription = fields.Char(
        string="Brake inscription", compute="_compute_wagon_data",
        inverse="_inverse_wagon_data", store=True, readonly=False,
        help="E.g. KE-GP-A. Shared with the wagon and its other forms.",
    )
    test_type_id = fields.Many2one(
        "fsm.brake.test.type", string="Brake test type", ondelete="restrict",
    )
    performer_id = fields.Many2one(
        "fsm.person", string="Performed by",
        help="Technician who carried out the test. Proposed from the work order.",
    )
    filled_by_id = fields.Many2one(
        "res.users", string="Entered by", default=lambda self: self.env.user,
        readonly=True, copy=False,
    )
    device_ids = fields.Many2many(
        "fsm.brake.test.device", string="Brake test devices",
        help="Measuring tools used. Managers add devices under Configuration.",
    )
    instruments_note = fields.Char(string="Other measuring tools")
    removed_parts = fields.Text(string="Removed pneumatic components (serial numbers)")
    mounted_parts = fields.Text(string="Mounted pneumatic components (serial numbers)")
    note = fields.Text(string="Remarks")
    # --- rows -------------------------------------------------------------
    work_line_ids = fields.One2many(
        "fsm.brake.test.work.line", "test_id", string="Work carried out", copy=False,
    )
    measure_line_ids = fields.One2many(
        "fsm.brake.test.measure.line", "test_id", string="Measurements", copy=False,
    )
    # --- result -----------------------------------------------------------
    result_proposal = fields.Selection(
        RESULTS + [("pending", "Pending")], compute="_compute_result_proposal",
        string="Proposed result",
    )
    deviation_text = fields.Text(compute="_compute_result_proposal")
    result = fields.Selection(
        RESULTS, string="Final result", tracking=True,
        help="Proposed from the work and the measurements. OK despite a "
        "deviation needs a reason.",
    )
    result_note = fields.Char(
        string="Reason for OK",
        help="Required when the result is OK while a work item is Not OK or "
        "a measurement is out of its limits.",
    )
    # --- completion and validation ----------------------------------------
    completed_by_id = fields.Many2one("res.users", readonly=True, copy=False)
    completed_at = fields.Datetime(readonly=True, copy=False)
    validated_by_id = fields.Many2one(
        "res.users", string="Validated by", readonly=True, copy=False,
    )
    validated_at = fields.Datetime(string="Validated on", readonly=True, copy=False)
    reject_reason = fields.Text(string="Rejection reason", readonly=True, copy=False)
    can_validate = fields.Boolean(compute="_compute_can_validate")

    # ------------------------------------------------------------------
    # computes
    # ------------------------------------------------------------------
    @api.depends("order_id.inspection_ids", "order_id.inspection_ids.type_id")
    def _compute_inspection_id(self):
        for test in self:
            test.inspection_id = test.order_id.inspection_ids.filtered(
                "is_brake_test"
            )[:1]

    @api.depends("inspection_id.brake_test_form_id")
    def _compute_form_id(self):
        Form = self.env["fsm.brake.test.form"]
        for test in self:
            if test.inspection_id.brake_test_form_id:
                test.form_id = test.inspection_id.brake_test_form_id
            elif not test.form_id:
                test.form_id = Form._get_default()

    def _inverse_form_id(self):
        for test in self:
            line = test.inspection_id
            if (
                line and test.form_id and line.brake_test_form_id != test.form_id
                and line.dossier_id.state not in ("closed", "cancelled")
            ):
                line.brake_test_form_id = test.form_id

    def _compute_replaced_by_id(self):
        replacements = self.search([("replaces_id", "in", self.ids)])
        for test in self:
            test.replaced_by_id = replacements.filtered(
                lambda r, rec=test: r.replaces_id == rec
            )[:1]

    @api.depends("lot_id", "lot_id.lot_properties", "state")
    def _compute_wagon_data(self):
        # The wagon's serial number is the source of truth while the test is
        # open. Locked tests keep the values they were recorded with.
        for test in self:
            lot = test.lot_id
            values = lot._get_wagon_values() if lot.product_id else {}
            for fname, key in WAGON_FIELDS.items():
                if test.state in OPEN_STATES and key in values:
                    value = convert_value(values[key], "char")
                    test[fname] = value or False
                else:
                    test[fname] = test[fname]

    def _inverse_wagon_data(self):
        for test in self:
            if test.state in OPEN_STATES and test.lot_id.product_id:
                test.lot_id._set_wagon_values({
                    key: test[fname] for fname, key in WAGON_FIELDS.items()
                })

    @api.depends(
        "work_line_ids.result", "measure_line_ids.out_of_range",
        "measure_line_ids.measured",
    )
    def _compute_result_proposal(self):
        for test in self:
            problems = test._get_deviations()
            test.deviation_text = "\n".join(problems) or False
            if problems:
                test.result_proposal = "not_ok"
            elif any(not line.result for line in test.work_line_ids):
                test.result_proposal = "pending"
            else:
                test.result_proposal = "ok"

    def _compute_can_validate(self):
        is_validator = self.env.user.has_group(VALIDATOR_GROUP)
        for test in self:
            test.can_validate = is_validator and test.state == "done"

    def _get_deviations(self):
        self.ensure_one()
        problems = [
            _("Not OK: %s", line.name)
            for line in self.work_line_ids if line.result == "not_ok"
        ]
        problems += [
            _(
                "%(name)s: %(value)s %(unit)s is outside %(limits)s",
                name=line.name, value=_fmt(line.measured), unit=line.unit or "",
                limits=line.limits_text(),
            )
            for line in self.measure_line_ids if line.out_of_range
        ]
        return problems

    # ------------------------------------------------------------------
    # constraints
    # ------------------------------------------------------------------
    def init(self):
        # One active (not replaced) test per work order.
        self.env.cr.execute(
            """
            CREATE UNIQUE INDEX IF NOT EXISTS fsm_brake_test_order_active_uniq
            ON fsm_brake_test (order_id) WHERE state != 'replaced'
            """
        )

    @api.constrains("order_id", "state")
    def _check_one_per_order(self):
        for test in self.filtered(lambda r: r.state != "replaced"):
            count = self.search_count([
                ("order_id", "=", test.order_id.id),
                ("state", "!=", "replaced"),
            ])
            if count > 1:
                raise ValidationError(_(
                    "Work order %s already has a brake test.", test.order_id.name,
                ))

    # ------------------------------------------------------------------
    # creation
    # ------------------------------------------------------------------
    @api.model
    def _keeper_marking(self, equipment):
        if "keeper_code_id" in equipment._fields and equipment.keeper_code_id:
            return equipment.keeper_code_id.name
        return equipment.managed_by_id.name or False

    @api.model
    def _previous_measurements(self, equipment):
        """Measurement type -> (nominal, min, max) of the last test of the wagon."""
        previous = self.search([
            ("equipment_id", "=", equipment.id),
            ("state", "in", ("done", "validated", "replaced")),
        ], order="date desc, id desc", limit=1)
        return {
            line.measure_type_id.id: (line.nominal, line.min_value, line.max_value)
            for line in previous.measure_line_ids
            if line.measure_type_id and (line.nominal or line.min_value or line.max_value)
        }

    @api.model
    def _prepare_from_order(self, order):
        """Values for a new test of ``order``, prefilled from the wagon."""
        equipment = order.equipment_id or order.equipment_ids[:1]
        if not equipment:
            raise UserError(_(
                "Select a wagon on work order %s before entering the brake test.",
                order.name,
            ))
        technician_user = order.person_id.partner_id.user_ids[:1]
        previous = self._previous_measurements(equipment)
        measure_lines = []
        for mtype in self.env["fsm.brake.test.measure.type"].search([]):
            vals = {
                "measure_type_id": mtype.id,
                "sequence": mtype.sequence,
            }
            if mtype.id in previous:
                nominal, low, high = previous[mtype.id]
                vals.update(nominal=nominal, min_value=low, max_value=high)
            elif mtype.nominal_default:
                vals["nominal"] = mtype.nominal_default
            measure_lines.append(Command.create(vals))
        return {
            "order_id": order.id,
            "equipment_id": equipment.id,
            "lot_id": equipment.lot_id.id,
            "company_id": order.company_id.id or self.env.company.id,
            "wagon_number": equipment.lot_id.name or equipment.name,
            "keeper_marking": self._keeper_marking(equipment),
            "customer_reference": order.dossier_id.customer_reference or False,
            "filled_by_id": (technician_user or self.env.user).id,
            "performer_id": order.person_id.id,
            "work_line_ids": [
                Command.create({"work_id": work.id, "sequence": work.sequence})
                for work in self.env["fsm.brake.test.work"].search([])
            ],
            "measure_line_ids": measure_lines,
        }

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not self.env.context.get("brake_test_workflow") and (
                set(vals) & (WORKFLOW_FIELDS - {"order_id", "equipment_id", "lot_id"})
            ):
                raise UserError(_("Use the workflow buttons."))
            order = self.env["fsm.order"].browse(vals.get("order_id"))
            if order.dossier_id.state in ("closed", "cancelled"):
                raise UserError(_(
                    "Dossier %s is closed or cancelled.", order.dossier_id.name,
                ))
            if vals.get("name", _("New")) == _("New"):
                vals["name"] = self.env["ir.sequence"].next_by_code(
                    "fsm.brake.test"
                ) or _("New")
        return super().create(vals_list)

    # ------------------------------------------------------------------
    # editing and locking
    # ------------------------------------------------------------------
    def _check_editable(self):
        for test in self:
            if test.state in LOCKED_STATES:
                raise UserError(_(
                    "Brake test %s is completed and locked.", test.name,
                ))
            if test.dossier_id.state in ("closed", "cancelled"):
                raise UserError(_(
                    "Dossier %s is closed or cancelled.", test.dossier_id.name,
                ))

    def write(self, vals):
        if self.env.context.get("brake_test_workflow"):
            return super().write(vals)
        input_fields = {
            fname for fname in vals
            if not fname.startswith(("message_", "activity_"))
        }
        if not input_fields or input_fields <= ALWAYS_EDITABLE:
            return super().write(vals)
        if WORKFLOW_FIELDS & input_fields:
            raise UserError(_(
                "Use the workflow buttons; the work order and wagon of a brake "
                "test cannot be changed."
            ))
        self._check_editable()
        res = super().write(vals)
        self._mark_in_progress()
        return res

    def _workflow_write(self, vals):
        return self.with_context(brake_test_workflow=True).write(vals)

    def _set_line(self, vals):
        """Update the dossier line, unless the dossier is closed."""
        for test in self:
            line = test.inspection_id
            if line and line.dossier_id.state not in ("closed", "cancelled"):
                line.write(vals)

    def _mark_in_progress(self):
        todo = self.filtered(lambda r: r.state == "draft")
        if todo:
            todo._workflow_write({"state": "progress"})
            for test in todo:
                if test.inspection_id.work_status not in ("done", "cancelled"):
                    test._set_line({"work_status": "in_progress", "result": "pending"})

    def unlink(self):
        if self.filtered(lambda r: r.state != "draft"):
            raise UserError(_("Only brake tests that are not started can be deleted."))
        return super().unlink()

    # ------------------------------------------------------------------
    # workflow
    # ------------------------------------------------------------------
    def _get_missing_info(self):
        self.ensure_one()
        missing = []
        for fname in ("wagon_number", "test_type_id", "performer_id"):
            if not self[fname]:
                missing.append(self._fields[fname]._description_string(self.env))
        if not self.device_ids and not self.instruments_note:
            missing.append(_("Brake test device or other measuring tool"))
        for line in self.work_line_ids:
            if not line.result:
                missing.append(_("Result of: %s", line.name))
        if not self.result:
            missing.append(self._fields["result"]._description_string(self.env))
        elif (
            self.result == "ok" and self.result_proposal == "not_ok"
            and not self.result_note
        ):
            missing.append(_(
                "Reason for OK: the result is OK while there are deviations"
            ))
        return missing

    def action_use_proposal(self):
        for test in self:
            if test.result_proposal in ("ok", "not_ok"):
                test.result = test.result_proposal
        return True

    def action_complete(self):
        for test in self:
            test._check_editable()
            if not test.result and test.result_proposal in ("ok", "not_ok"):
                test.result = test.result_proposal
            missing = test._get_missing_info()
            if missing:
                raise UserError(
                    _("Fill in these fields before completing the brake test:\n%s")
                    % "\n".join("- %s" % item for item in missing)
                )
            vals = {
                "state": "done",
                "completed_by_id": self.env.user.id,
                "completed_at": fields.Datetime.now(),
                "reject_reason": False,
            }
            if not test.date:
                vals["date"] = fields.Date.context_today(test)
            test._workflow_write(vals)
            test.message_post(body=_(
                "Brake test completed (%s), waiting for validation.",
                test._result_label(),
            ))
        return True

    def _check_validator(self):
        if not self.env.user.has_group(VALIDATOR_GROUP):
            raise UserError(_(
                "Only a brake test validator can validate or reject a brake test."
            ))
        for test in self:
            if test.state != "done":
                raise UserError(_("Brake test %s is not waiting for validation.", test.name))
            if self.env.user in test.performer_id.partner_id.user_ids:
                raise UserError(_(
                    "The validator cannot be the technician who performed the "
                    "brake test (%s).", test.performer_id.name,
                ))

    def action_validate(self):
        self._check_validator()
        for test in self:
            test._workflow_write({
                "state": "validated",
                "validated_by_id": self.env.user.id,
                "validated_at": fields.Datetime.now(),
            })
            test._set_line({
                "work_status": "done",
                "result": "passed" if test.result == "ok" else "failed",
                "date_performed": test.date,
            })
            test.message_post(body=_("Brake test validated (%s).", test._result_label()))
        return True

    def action_open_reject(self):
        self._check_validator()
        return {
            "type": "ir.actions.act_window",
            "name": _("Reject brake test"),
            "res_model": "fsm.brake.test.reject",
            "view_mode": "form",
            "target": "new",
            "context": {"default_test_id": self.id},
        }

    def _reject(self, reason):
        self._check_validator()
        for test in self:
            test._workflow_write({
                "state": "progress",
                "reject_reason": reason,
                "completed_by_id": False,
                "completed_at": False,
            })
            test._set_line({"work_status": "in_progress", "result": "pending"})
            test.message_post(body=_("Brake test rejected: %s", reason))
        return True

    def action_correct(self):
        """Replace a validated test by a new, editable copy."""
        self.ensure_one()
        if self.state != "validated":
            raise UserError(_("Only a validated brake test can be corrected."))
        if self.dossier_id.state in ("closed", "cancelled"):
            raise UserError(_(
                "Dossier %s is closed or cancelled.", self.dossier_id.name,
            ))
        self._workflow_write({"state": "replaced"})
        self.flush_recordset(["state"])
        header = self.copy_data()[0]
        for fname in ("name", "uic", "brake_inscription"):
            header.pop(fname, None)
        header.update({
            "order_id": self.order_id.id,
            "equipment_id": self.equipment_id.id,
            "lot_id": self.lot_id.id,
            "form_id": self.form_id.id,
            "replaces_id": self.id,
            "state": "progress",
            "work_line_ids": [
                Command.create(line.copy_data({"test_id": False})[0])
                for line in self.work_line_ids
            ],
            "measure_line_ids": [
                Command.create(line.copy_data({"test_id": False})[0])
                for line in self.measure_line_ids
            ],
        })
        new = self.with_context(brake_test_workflow=True).create(header)
        new._set_line({"work_status": "in_progress", "result": "pending"})
        self.message_post(body=_("Replaced by %s for a correction.", new.name))
        new.message_post(body=_("Correction of %s.", self.name))
        return new._get_form_action()

    # ------------------------------------------------------------------
    # printing
    # ------------------------------------------------------------------
    def _get_report(self):
        self.ensure_one()
        return self.form_id.report_id or self.env.ref(
            "fieldservice_brake_test.action_report_brake_test_rsn"
        )

    def action_print(self):
        self.ensure_one()
        return self._get_report().report_action(self)

    def action_print_preview(self):
        """Open the PDF in a new browser tab."""
        self.ensure_one()
        return {
            "type": "ir.actions.act_url",
            "url": "/report/pdf/%s/%s" % (self._get_report().report_name, self.id),
            "target": "new",
        }

    def _get_form_action(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Brake test"),
            "res_model": "fsm.brake.test",
            "res_id": self.id,
            "view_mode": "form",
            "views": [(False, "form")],
            "target": "current",
        }

    def _result_label(self):
        self.ensure_one()
        return dict(self._fields["result"]._description_selection(self.env)).get(
            self.result, ""
        )

    # Helpers for the report template.
    def report_date(self):
        self.ensure_one()
        return self.date.strftime("%d/%m/%Y") if self.date else ""

    def report_datetime(self, fname):
        """Date of a datetime field in the user's time zone, dd/mm/yyyy."""
        self.ensure_one()
        if not self[fname]:
            return ""
        local = fields.Datetime.context_timestamp(self, self[fname])
        return local.strftime("%d/%m/%Y")

    def printed_measure_lines(self):
        """Rows with a measured value or a remark (empty rows are not printed)."""
        self.ensure_one()
        return self.measure_line_ids.filtered(lambda l: l.measured or l.note)

    def devices_text(self):
        self.ensure_one()
        parts = self.device_ids.mapped("display_name")
        if self.instruments_note:
            parts.append(self.instruments_note)
        return ", ".join(parts)


class FsmBrakeTestWorkLine(models.Model):
    _name = "fsm.brake.test.work.line"
    _description = "Brake test work line"
    _order = "sequence, id"

    test_id = fields.Many2one(
        "fsm.brake.test", required=True, ondelete="cascade", index=True,
    )
    state = fields.Selection(related="test_id.state")
    company_id = fields.Many2one(related="test_id.company_id", store=True)
    sequence = fields.Integer(default=10)
    work_id = fields.Many2one(
        "fsm.brake.test.work", string="Work", required=True, ondelete="restrict",
    )
    name = fields.Char(related="work_id.name", string="Work item")
    mobile_skip = fields.Boolean(related="work_id.mobile_skip")
    result = fields.Selection(WORK_RESULTS)
    note = fields.Char(string="Remark")

    @api.constrains("result", "work_id")
    def _check_not_done(self):
        for line in self:
            if line.result == "not_done" and not line.work_id.mobile_skip:
                raise ValidationError(_(
                    "'%s' cannot be skipped: choose OK or Not OK.", line.name,
                ))

    def _check_test_editable(self):
        if not self.env.context.get("brake_test_workflow"):
            self.test_id._check_editable()

    @api.model_create_multi
    def create(self, vals_list):
        lines = super().create(vals_list)
        lines._check_test_editable()
        return lines

    def write(self, vals):
        self._check_test_editable()
        res = super().write(vals)
        self.test_id._mark_in_progress()
        return res

    def unlink(self):
        self._check_test_editable()
        return super().unlink()


class FsmBrakeTestMeasureLine(models.Model):
    _name = "fsm.brake.test.measure.line"
    _description = "Brake test measurement line"
    _order = "sequence, id"

    test_id = fields.Many2one(
        "fsm.brake.test", required=True, ondelete="cascade", index=True,
    )
    state = fields.Selection(related="test_id.state")
    company_id = fields.Many2one(related="test_id.company_id", store=True)
    sequence = fields.Integer(default=10)
    measure_type_id = fields.Many2one(
        "fsm.brake.test.measure.type", string="Measurement type", required=True,
        ondelete="restrict",
    )
    name = fields.Char(related="measure_type_id.name", string="Measurement")
    unit = fields.Char(related="measure_type_id.unit")
    nominal = fields.Float(string="Nominal", digits=(16, 3))
    min_value = fields.Float(
        string="Minimum", digits=(16, 3), compute="_compute_limits",
        store=True, readonly=False, precompute=True,
        help="Set from the nominal value or the default of the measurement; "
        "can be changed. 0 = no minimum.",
    )
    max_value = fields.Float(
        string="Maximum", digits=(16, 3), compute="_compute_limits",
        store=True, readonly=False, precompute=True,
        help="Set from the nominal value or the default of the measurement; "
        "can be changed. 0 = no maximum.",
    )
    measured = fields.Float(
        string="Measured", digits=(16, 3),
        help="Leave empty (0) when the wagon does not have this item: the row "
        "is then not printed.",
    )
    note = fields.Char(string="Remark")
    out_of_range = fields.Boolean(
        string="Out of limits", compute="_compute_out_of_range", store=True,
    )

    @api.depends("nominal", "measure_type_id")
    def _compute_limits(self):
        for line in self:
            mtype = line.measure_type_id
            if not mtype or mtype.limit_mode == "free":
                line.min_value = line.min_value
                line.max_value = line.max_value
                continue
            line.min_value, line.max_value = mtype._limits(line.nominal)

    @api.depends("measured", "min_value", "max_value")
    def _compute_out_of_range(self):
        for line in self:
            value = line.measured
            line.out_of_range = bool(value) and (
                (line.min_value and float_compare(value, line.min_value, 3) < 0)
                or (line.max_value and float_compare(value, line.max_value, 3) > 0)
            )

    def limits_text(self):
        self.ensure_one()
        if self.min_value and self.max_value:
            return "%s - %s" % (_fmt(self.min_value), _fmt(self.max_value))
        if self.min_value:
            return ">= %s" % _fmt(self.min_value)
        if self.max_value:
            return "<= %s" % _fmt(self.max_value)
        return ""

    def fmt(self, fname):
        self.ensure_one()
        return _fmt(self[fname])

    def _check_test_editable(self):
        if not self.env.context.get("brake_test_workflow"):
            self.test_id._check_editable()

    @api.model_create_multi
    def create(self, vals_list):
        lines = super().create(vals_list)
        lines._check_test_editable()
        return lines

    def write(self, vals):
        self._check_test_editable()
        res = super().write(vals)
        self.test_id._mark_in_progress()
        return res

    def unlink(self):
        self._check_test_editable()
        return super().unlink()
