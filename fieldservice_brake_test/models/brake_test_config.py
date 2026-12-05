# Copyright 2026 TI-Consulting
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
"""Dropdown tables of the brake test: test types, work items, measurements,
brake test devices and print layouts."""

from odoo import api, fields, models

LIMIT_MODES = [
    ("nominal", "From the nominal value"),
    ("fixed", "Fixed minimum / maximum"),
    ("free", "Entered per test"),
]


class FsmBrakeTestType(models.Model):
    _name = "fsm.brake.test.type"
    _description = "Brake test type"
    _order = "sequence, id"

    name = fields.Char(required=True, translate=True)
    code = fields.Char(required=True)
    print_label = fields.Char(
        string="Printed as", required=True,
        help="Text of the tick box on the printed form, e.g. Br0 St1.",
    )
    is_function_test = fields.Boolean(
        string="Function test",
        help="Printed in the Function test box instead of the brake revision boxes.",
    )
    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True)

    _sql_constraints = [
        ("code_uniq", "unique(code)", "The code of a brake test type must be unique."),
    ]


class FsmBrakeTestWork(models.Model):
    _name = "fsm.brake.test.work"
    _description = "Brake test work item"
    _order = "sequence, id"

    name = fields.Char(required=True, translate=True)
    print_de = fields.Char(string="Printed text (German)")
    print_nl = fields.Char(string="Printed text (Dutch)")
    mobile_skip = fields.Boolean(
        string="May be skipped on mobile jobs",
        help="Marked (M) on the form: may get 'Not done (mobile)' instead of "
        "OK / Not OK when the work is done by the mobile team.",
    )
    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True)


class FsmBrakeTestMeasureType(models.Model):
    _name = "fsm.brake.test.measure.type"
    _description = "Brake test measurement"
    _order = "sequence, id"

    name = fields.Char(required=True, translate=True)
    code = fields.Char(required=True)
    print_de = fields.Char(string="Printed text (German)")
    print_nl = fields.Char(string="Printed text (Dutch)")
    print_hint = fields.Char(
        string="Printed hint", help="Small text under the name, e.g. the tolerance.",
    )
    unit = fields.Char(required=True, help="bar, mm, s, ...")
    limit_mode = fields.Selection(
        LIMIT_MODES, string="Minimum / maximum", required=True, default="free",
        help="From the nominal value: minimum = nominal - tolerance, maximum = "
        "nominal + tolerance, as soon as the nominal value is entered.\n"
        "Fixed: the default minimum and maximum below.\n"
        "Entered per test: no default.\n"
        "The values can always be changed on the test.",
    )
    nominal_default = fields.Float(string="Default nominal value", digits=(16, 3))
    tolerance_minus = fields.Float(string="Tolerance -", digits=(16, 3))
    tolerance_plus = fields.Float(string="Tolerance +", digits=(16, 3))
    min_default = fields.Float(string="Default minimum", digits=(16, 3))
    max_default = fields.Float(string="Default maximum", digits=(16, 3))
    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True)

    _sql_constraints = [
        ("code_uniq", "unique(code)", "The code of a brake test measurement must be unique."),
    ]

    def _limits(self, nominal):
        """(minimum, maximum) for ``nominal``; 0 means no limit."""
        self.ensure_one()
        if self.limit_mode == "nominal":
            if not nominal:
                return 0.0, 0.0
            low = nominal - self.tolerance_minus if self.tolerance_minus else 0.0
            high = nominal + self.tolerance_plus if self.tolerance_plus else 0.0
            return low, high
        if self.limit_mode == "fixed":
            return self.min_default, self.max_default
        return 0.0, 0.0


class FsmBrakeTestDevice(models.Model):
    _name = "fsm.brake.test.device"
    _description = "Brake test device"
    _order = "name, id"

    name = fields.Char(required=True)
    serial_number = fields.Char(required=True)
    note = fields.Char()
    company_id = fields.Many2one("res.company", default=lambda self: self.env.company)
    active = fields.Boolean(default=True)

    @api.depends("name", "serial_number")
    def _compute_display_name(self):
        for device in self:
            device.display_name = (
                "%s (%s)" % (device.name, device.serial_number)
                if device.serial_number else device.name
            )


class FsmBrakeTestForm(models.Model):
    _name = "fsm.brake.test.form"
    _description = "Brake test print layout"
    _order = "sequence, id"

    name = fields.Char(required=True)
    code = fields.Char(required=True)
    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True)
    report_id = fields.Many2one(
        "ir.actions.report", string="Report", required=True, ondelete="restrict",
        domain="[('model', '=', 'fsm.brake.test')]",
    )
    is_default = fields.Boolean(string="Default layout")
    reference = fields.Char(string="Source document")

    _sql_constraints = [
        ("code_uniq", "unique(code)", "The code of a brake test layout must be unique."),
    ]

    @api.model
    def _get_default(self):
        return self.search([("is_default", "=", True)], limit=1) or self.search([], limit=1)
