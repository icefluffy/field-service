# Copyright 2026 TI-Consulting
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
"""Choice tables of the JNS check: reasons, damage types and print layouts."""

from odoo import api, fields, models

DAMAGE_CATEGORIES = [
    ("tread_single", "Single crack on the tread"),
    ("tread_multiple", "Multiple cracks on the tread"),
    ("rim_web", "Cracks in rim and/or web"),
    ("thermal", "Thermal overload"),
    ("brake_block", "Brake block anomaly"),
    ("other", "Other"),
]


class FsmJnsReason(models.Model):
    _name = "fsm.jns.reason"
    _description = "JNS check reason"
    _order = "sequence, id"

    name = fields.Char(required=True, translate=True)
    code = fields.Char(
        required=True,
        help="Technical key, used by the customer layouts (e.g. the MII report).",
    )
    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True)
    e2_not_allowed = fields.Boolean(
        string="E2 not allowed",
        help="Warn when a wheelset is checked with E2 (without the wheel-rail "
        "contact area and the brake block areas) for this reason.",
    )

    _sql_constraints = [
        ("code_uniq", "unique(code)", "The code of a JNS reason must be unique."),
    ]


class FsmJnsDamageType(models.Model):
    _name = "fsm.jns.damage.type"
    _description = "JNS damage type"
    _order = "sequence, id"

    name = fields.Char(required=True, translate=True)
    code = fields.Char(required=True)
    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True)
    category = fields.Selection(
        DAMAGE_CATEGORIES, required=True, default="other",
        help="Column of the customer layouts in which this damage is ticked.",
    )

    _sql_constraints = [
        ("code_uniq", "unique(code)", "The code of a JNS damage type must be unique."),
    ]


class FsmJnsForm(models.Model):
    _name = "fsm.jns.form"
    _description = "JNS check print layout"
    _order = "sequence, id"

    name = fields.Char(required=True)
    code = fields.Char(required=True)
    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True)
    report_id = fields.Many2one(
        "ir.actions.report", string="Report", required=True, ondelete="restrict",
        domain="[('model', '=', 'fsm.jns.check')]",
    )
    lang = fields.Selection(
        [("en", "English"), ("fr", "French"), ("de", "German")],
        string="Form language",
        help="Language of the printed customer form, for layouts that exist "
        "in several languages.",
    )
    is_default = fields.Boolean(
        string="Default layout",
        help="Used when no layout matches the customer, keeper or owner.",
    )
    partner_ids = fields.Many2many(
        "res.partner", string="Customers / keepers",
        help="Proposed automatically for dossiers of these customers, or "
        "for wagons of these keepers or owners.",
    )
    match_keywords = fields.Char(
        string="Name contains",
        help="Comma-separated words. Proposed automatically when the name of "
        "the customer, keeper or owner contains one of them, e.g. lineas.",
    )
    logo = fields.Image(
        max_width=800, max_height=300,
        help="Logo printed in the header of this customer layout, as on the "
        "customer's own form. Leave empty to print no logo. The RSN layout "
        "always prints the company logo.",
    )
    reference = fields.Char(
        string="Source document",
        help="Reference of the paper or customer form this layout follows.",
    )

    _sql_constraints = [
        ("code_uniq", "unique(code)", "The code of a JNS layout must be unique."),
    ]

    @api.model
    def _find_for_partners(self, partners):
        """Layout for these partners: by partner, then by name, then default."""
        forms = self.search([])
        if partners:
            partners |= partners.commercial_partner_id
            for form in forms:
                if form.partner_ids & partners:
                    return form
            names = " ".join(partners.mapped("name")).casefold()
            for form in forms:
                words = [
                    w.strip().casefold()
                    for w in (form.match_keywords or "").split(",") if w.strip()
                ]
                if any(word in names for word in words):
                    return form
        return forms.filtered("is_default")[:1] or forms[:1]
