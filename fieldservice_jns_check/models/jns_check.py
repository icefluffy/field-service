# Copyright 2026 TI-Consulting
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
"""JNS check: digital version of paper form FG04-01_03-01.03.

Visual check of the wheelsets after the Gotthard accident (JNS "Broken
Wheels"). One record per work order; it can be printed in the RSN layout
or in the layout of the customer (ECM), chosen on the dossier line.
"""

from odoo import Command, _, api, fields, models
from odoo.exceptions import UserError, ValidationError

MAX_WHEELSETS = 8
OPEN_STATES = ("draft", "progress")
LOCKED_STATES = ("done", "replaced")

CHECK_LEVELS = [
    ("ec", "EC"),
    ("e1", "E1"),
    ("e2", "E2"),
]
RESULTS = [("ok", "OK"), ("not_ok", "Not OK")]
WHITE_STRIPE = [
    ("present", "Present"),
    ("removed", "Present, removed"),
    ("absent", "Not present"),
]

# Workflow fields: only set by the buttons, never by normal edits.
WORKFLOW_FIELDS = {
    "state", "completed_by_id", "completed_at", "replaces_id",
    "order_id", "equipment_id", "lot_id",
}
# Fields that may still change on a completed record: the print layout is
# only a view of the data.
ALWAYS_EDITABLE = {"form_id"}

LINE_COPY_FIELDS = [
    "position", "wheelset_number", "wheelset_type", "check_level",
    "sound_test", "result", "damage_a_ids", "damage_b_ids", "damage_code_ids",
    "damage_note", "diameter", "white_stripe", "replacement_number",
    "replacement_diameter",
]

# Fixed texts of the VPI IS-WI traceability form (IT-2026-02), in the
# languages of the customer form. Printed as on the original, not translated.
ISWI_TEXTS = {
    "fr": {
        "title": "FICHE DE TRAÇABILITÉ IS-WI",
        "subtitle": "selon JNS « Accident Gotthard Tunnel – Broken wheels »",
        "a": "Identification", "wagon": "N° de wagon",
        "workshop": "Nom de l’atelier / Équipe mobile",
        "select": "Cocher le contrôle IS-WI possible dans la colonne « Type de contrôle » ci-dessous :",
        "ec": "Contrôle complet à 360° selon point 02, y compris la zone de contact rail/roue ainsi que les zones sous semelles de frein",
        "e1": "Contrôle partiel sans la zone de contact rail/roue mais avec la zone sous semelles de frein",
        "e2": "Contrôle partiel sans la zone de contact rail/roue ni la zone sous semelles de frein",
        "b": "Contrôle par essieu", "position": "Position essieu",
        "type": "Type de contrôle (IS-WI)", "date": "Date du contrôle",
        "marked": "Relevé sur l’essieu *", "diameter": "Diamètre inscrit",
        "number": "N° essieu", "wtype": "Type essieu", "result": "Résultat *",
        "ok": "OK", "not_ok": "Non OK",
        "note": "* Relevé : mentionner tel que visible sur l’essieu, mentionner « NA » si non déterminable. * Résultat : cocher « x » dans la case en fonction du résultat.",
        "c": "Défauts constatés (si résultat Non OK)",
        "finding": "Constat ↓ / Roue →", "wheelset": "Essieu",
        "d1": "Fig. 6 – Fissure unique sur la table de roulement",
        "d2": "Fig. 6 – Fissures multiples sur la table de roulement",
        "d3": "Fig. 7 – Fissures dans la jante et/ou la toile",
        "d4": "Fig. 8 – Indications de surcharge thermique",
        "d5": "Anomalies sur semelles de frein (hors usure normale)",
        "remarks": "Observations", "d": "Validation",
        "vdate": "Date", "inspector": "Contrôleur (nom et signature)",
    },
    "de": {
        "title": "IS-WI-RÜCKVERFOLGBARKEITSFORMULAR",
        "subtitle": "gemäß JNS „Unfall Gotthard-Tunnel – Radbrüche“",
        "a": "Identifikation", "wagon": "Wagennummer",
        "workshop": "Name der Werkstatt / des mobilen Teams",
        "select": "Zutreffende IS-WI-Prüfung in der Spalte „Prüfart“ markieren:",
        "ec": "Vollständige 360°-Prüfung gemäß Punkt 02, einschließlich Rad-Schiene-Kontaktfläche sowie der Bereiche unter den Bremssohlen",
        "e1": "Teilprüfung ohne Rad-Schiene-Kontaktfläche, aber mit den Bereichen unter den Bremssohlen",
        "e2": "Teilprüfung ohne Rad-Schiene-Kontaktfläche und ohne Bereiche unter den Bremssohlen",
        "b": "Prüfung je Radsatz", "position": "Radsatz-position",
        "type": "Prüfart (IS-WI)", "date": "Prüfdatum",
        "marked": "Angabe am Radsatz *", "diameter": "Durchmesser angeschrieben",
        "number": "RS Nr", "wtype": "RS Bauart", "result": "Ergebnis *",
        "ok": "OK", "not_ok": "Nicht OK",
        "note": "* Angabe: gemäß Kennzeichnung auf der Radsatzwelle; falls nicht ermittelbar, „NA“ eintragen. * Ergebnis: im entsprechenden Feld mit „x“ markieren.",
        "c": "Festgestellte Mängel (bei Ergebnis „Nicht OK“)",
        "finding": "Befund ↓ / Rad →", "wheelset": "Radsatz",
        "d1": "Abb. 6: Einzelner Riss auf der Lauffläche",
        "d2": "Abb. 6: Mehrere Risse auf der Lauffläche",
        "d3": "Abb. 7: Risse im Radkranz und/oder Radsteg",
        "d4": "Abb. 8: Anzeichen thermischer Überlastung",
        "d5": "Auffälligkeiten an den Bremssohlen (über normalen Verschleiß hinaus)",
        "remarks": "Bemerkungen", "d": "Bestätigung",
        "vdate": "Datum", "inspector": "Prüfer (Name und Unterschrift)",
    },
    "en": {
        "title": "IS-WI TRACEABILITY FORM",
        "subtitle": "based on JNS “Gotthard Tunnel Accident – Broken Wheels”",
        "a": "Identification", "wagon": "Wagon number",
        "workshop": "Workshop name / Mobile team",
        "select": "Select the applicable IS-WI inspection type in the “Inspection type” column:",
        "ec": "Complete 360° inspection as per point 02, including the rail/wheel contact area and the areas beneath the brake blocks",
        "e1": "Partial inspection (excluding the rail/wheel contact area, but including the area beneath the brake blocks)",
        "e2": "Partial inspection (excluding both the rail/wheel contact area and the area beneath the brake blocks)",
        "b": "Inspection per wheelset", "position": "Wheelset position",
        "type": "Inspection type (IS-WI)", "date": "Inspection date",
        "marked": "Wheelsets data *", "diameter": "Marked diameter",
        "number": "Wheelset no.", "wtype": "Wheelset type", "result": "Result *",
        "ok": "OK", "not_ok": "Not OK",
        "note": "* Marked data: record exactly as it appears on the wheelset; enter “NA” if it cannot be determined. * Result: mark with an “x” in the appropriate box.",
        "c": "Defects identified (if result is “Not OK”)",
        "finding": "Observation ↓ / Wheel →", "wheelset": "Wheelset",
        "d1": "Fig. 6: Single crack on the tread",
        "d2": "Fig. 6: Multiple cracks on the tread",
        "d3": "Fig. 7: Cracks in the rim and/or web",
        "d4": "Fig. 8: Signs of thermal overload",
        "d5": "Anomalies on brake blocks (excluding normal wear)",
        "remarks": "Remarks", "d": "Sign-off",
        "vdate": "Date", "inspector": "Inspector (name and signature)",
    },
}
ISWI_DEFECT_ROWS = [
    ("d1", "tread_single"), ("d2", "tread_multiple"), ("d3", "rim_web"),
    ("d4", "thermal"), ("d5", "brake_block"),
]


def _format_number(value):
    """866.0 -> '866', 865.5 -> '865.5'."""
    return ("%f" % value).rstrip("0").rstrip(".")


class FsmJnsCheck(models.Model):
    _name = "fsm.jns.check"
    _description = "JNS check (wheelsets)"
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
            ("done", "Completed"),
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
    customer_reference = fields.Char(
        related="dossier_id.customer_reference", string="Customer reference",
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
        "fsm.jns.check", string="Replaces", readonly=True,
        ondelete="restrict", copy=False,
    )
    replaced_by_id = fields.Many2one(
        "fsm.jns.check", string="Replaced by", compute="_compute_replaced_by_id",
    )
    form_id = fields.Many2one(
        "fsm.jns.form", string="Print layout",
        compute="_compute_form_id", inverse="_inverse_form_id",
        store=True, readonly=False, ondelete="restrict",
        help="Layout of the print preview: the RSN form or the form of the "
        "customer. Chosen on the dossier line; can be changed at any time.",
    )
    # --- header -----------------------------------------------------------
    wagon_number = fields.Char(string="Wagon number")
    wagon_type = fields.Char(
        string="Wagon type", help="E.g. Sgns 107. Used by some customer layouts.",
    )
    performer_id = fields.Many2one(
        "fsm.person", string="Performed by",
        help="Technician who carried out the check. Proposed from the work order.",
    )
    filled_by_id = fields.Many2one(
        "res.users", string="Entered by", default=lambda self: self.env.user,
        readonly=True, copy=False,
    )
    date = fields.Date(
        help="Date of the check. Left empty, it is set to the day the record "
        "is completed.",
    )
    workshop = fields.Char(
        string="Workshop / mobile team",
        default=lambda self: self.env.company.name,
    )
    reason_ids = fields.Many2many(
        "fsm.jns.reason", string="Reason for the check",
    )
    brake_block_count = fields.Integer(
        string="Brake blocks replaced (qty)",
    )
    instruments = fields.Char(string="Measuring instruments used")
    note = fields.Text(string="Remarks")
    # --- rows -------------------------------------------------------------
    line_ids = fields.One2many(
        "fsm.jns.check.line", "check_id", string="Wheelsets", copy=False,
    )
    line_count = fields.Integer(compute="_compute_line_summary")
    replaced_wheelset_count = fields.Integer(
        string="Wheelsets replaced (qty)", compute="_compute_line_summary",
    )
    result = fields.Selection(
        RESULTS + [("pending", "Pending")], compute="_compute_line_summary",
        string="Overall result",
    )
    e2_warning = fields.Text(compute="_compute_e2_warning")
    # --- completion -------------------------------------------------------
    completed_by_id = fields.Many2one("res.users", readonly=True, copy=False)
    completed_at = fields.Datetime(readonly=True, copy=False)

    # ------------------------------------------------------------------
    # computes
    # ------------------------------------------------------------------
    @api.depends("order_id.inspection_ids", "order_id.inspection_ids.type_id")
    def _compute_inspection_id(self):
        for check in self:
            lines = check.order_id.inspection_ids.filtered("is_jns_check")
            check.inspection_id = lines[:1]

    def _get_partners(self):
        self.ensure_one()
        partners = (
            self.equipment_id.managed_by_id
            | self.equipment_id.owned_by_id
            | self.dossier_id.customer_id
        )
        if "customer_id" in self.order_id._fields:
            partners |= self.order_id.customer_id
        return partners

    @api.depends("inspection_id.jns_form_id")
    def _compute_form_id(self):
        for check in self:
            if check.inspection_id.jns_form_id:
                check.form_id = check.inspection_id.jns_form_id
            elif not check.form_id:
                check.form_id = self.env["fsm.jns.form"]._find_for_partners(
                    check._get_partners()
                )

    def _inverse_form_id(self):
        for check in self:
            line = check.inspection_id
            if (
                line and check.form_id and line.jns_form_id != check.form_id
                and line.dossier_id.state not in ("closed", "cancelled")
            ):
                line.jns_form_id = check.form_id

    def _compute_replaced_by_id(self):
        replacements = self.search([("replaces_id", "in", self.ids)])
        for check in self:
            check.replaced_by_id = replacements.filtered(
                lambda r, rec=check: r.replaces_id == rec
            )[:1]

    @api.depends("line_ids", "line_ids.result", "line_ids.replacement_number")
    def _compute_line_summary(self):
        for check in self:
            lines = check.line_ids
            check.line_count = len(lines)
            check.replaced_wheelset_count = len(lines.filtered("replacement_number"))
            if not lines or any(not line.result for line in lines):
                check.result = "pending"
            elif any(line.result == "not_ok" for line in lines):
                check.result = "not_ok"
            else:
                check.result = "ok"

    @api.depends("reason_ids.e2_not_allowed", "line_ids.check_level", "line_ids.position")
    def _compute_e2_warning(self):
        for check in self:
            check.e2_warning = "\n".join(check._get_e2_problems()) or False

    def _get_e2_problems(self):
        self.ensure_one()
        reasons = self.reason_ids.filtered("e2_not_allowed")
        if not reasons:
            return []
        positions = self.line_ids.filtered(lambda l: l.check_level == "e2").mapped("position")
        if not positions:
            return []
        return [_(
            "E2 on position(s) %(pos)s while the reason is %(reasons)s. "
            "E2 is normally only allowed when no brake blocks were replaced "
            "and there are no signs of thermal overload.",
            pos=", ".join(str(p) for p in sorted(positions)),
            reasons=", ".join(reasons.mapped("name")),
        )]

    # ------------------------------------------------------------------
    # constraints
    # ------------------------------------------------------------------
    def init(self):
        # One active (not replaced) record per work order.
        self.env.cr.execute(
            """
            CREATE UNIQUE INDEX IF NOT EXISTS fsm_jns_check_order_active_uniq
            ON fsm_jns_check (order_id) WHERE state != 'replaced'
            """
        )

    @api.constrains("order_id", "state")
    def _check_one_per_order(self):
        for check in self.filtered(lambda r: r.state != "replaced"):
            count = self.search_count([
                ("order_id", "=", check.order_id.id),
                ("state", "!=", "replaced"),
            ])
            if count > 1:
                raise ValidationError(_(
                    "Work order %s already has a JNS check.", check.order_id.name,
                ))

    @api.constrains("line_ids")
    def _check_line_count(self):
        for check in self:
            if len(check.line_ids) > MAX_WHEELSETS:
                raise ValidationError(_(
                    "A wagon can have at most %s wheelsets.", MAX_WHEELSETS,
                ))

    @api.constrains("brake_block_count")
    def _check_brake_block_count(self):
        for check in self:
            if check.brake_block_count < 0:
                raise ValidationError(_("The number of brake blocks cannot be negative."))

    # ------------------------------------------------------------------
    # creation
    # ------------------------------------------------------------------
    @api.model
    def _prepare_from_order(self, order):
        """Values for a new record of ``order``, prefilled from the wagon."""
        equipment = order.equipment_id or order.equipment_ids[:1]
        if not equipment:
            raise UserError(_(
                "Select a wagon on work order %s before entering the JNS check.",
                order.name,
            ))
        technician_user = order.person_id.partner_id.user_ids[:1]
        wagon_type = False
        if equipment.lot_id.product_id:
            wagon_type = equipment.lot_id._get_wagon_values().get("uic_code") or False
        vals = {
            "order_id": order.id,
            "equipment_id": equipment.id,
            "lot_id": equipment.lot_id.id,
            "company_id": order.company_id.id or self.env.company.id,
            "wagon_number": equipment.lot_id.name or equipment.name,
            "wagon_type": wagon_type and str(wagon_type),
            "filled_by_id": (technician_user or self.env.user).id,
            "performer_id": order.person_id.id,
            "workshop": (order.company_id or self.env.company).name,
        }
        wheelsets = equipment.wheelset_ids.filtered(
            lambda w: 1 <= w.position <= MAX_WHEELSETS
        ).sorted("position")
        vals["line_ids"] = [
            Command.create({
                "position": wheelset.position,
                "wheelset_number": wheelset.serial_number,
                "wheelset_type": wheelset.wheelset_type,
            })
            for wheelset in wheelsets
        ]
        return vals

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not self.env.context.get("jns_check_workflow") and (
                set(vals) & {"state", "completed_by_id", "completed_at", "replaces_id"}
            ):
                raise UserError(_("Use the workflow buttons."))
            order = self.env["fsm.order"].browse(vals.get("order_id"))
            if order.dossier_id.state in ("closed", "cancelled"):
                raise UserError(_(
                    "Dossier %s is closed or cancelled.", order.dossier_id.name,
                ))
            if vals.get("name", _("New")) == _("New"):
                vals["name"] = self.env["ir.sequence"].next_by_code(
                    "fsm.jns.check"
                ) or _("New")
        return super().create(vals_list)

    # ------------------------------------------------------------------
    # editing and locking
    # ------------------------------------------------------------------
    def _check_editable(self):
        for check in self:
            if check.state in LOCKED_STATES:
                raise UserError(_(
                    "JNS check %s is completed and locked. Use 'Correct' to "
                    "make a new version.", check.name,
                ))
            if check.dossier_id.state in ("closed", "cancelled"):
                raise UserError(_(
                    "Dossier %s is closed or cancelled.", check.dossier_id.name,
                ))

    def write(self, vals):
        if self.env.context.get("jns_check_workflow"):
            return super().write(vals)
        input_fields = {
            fname for fname in vals
            if not fname.startswith(("message_", "activity_"))
        }
        if not input_fields or input_fields <= ALWAYS_EDITABLE:
            return super().write(vals)
        if WORKFLOW_FIELDS & input_fields:
            raise UserError(_(
                "Use the workflow buttons; the work order and wagon of a JNS "
                "check cannot be changed."
            ))
        self._check_editable()
        res = super().write(vals)
        self._mark_in_progress()
        return res

    def _workflow_write(self, vals):
        return self.with_context(jns_check_workflow=True).write(vals)

    def _mark_in_progress(self):
        todo = self.filtered(lambda r: r.state == "draft")
        if todo:
            todo._workflow_write({"state": "progress"})
            for check in todo:
                line = check.inspection_id
                if line and line.work_status not in ("done", "cancelled"):
                    line.write({"work_status": "in_progress", "result": "pending"})

    def unlink(self):
        if self.filtered(lambda r: r.state != "draft"):
            raise UserError(_("Only JNS checks that are not started can be deleted."))
        return super().unlink()

    # ------------------------------------------------------------------
    # workflow
    # ------------------------------------------------------------------
    def _get_missing_info(self):
        self.ensure_one()
        missing = []
        if not self.performer_id:
            missing.append(self._fields["performer_id"]._description_string(self.env))
        if not self.reason_ids:
            missing.append(self._fields["reason_ids"]._description_string(self.env))
        if not self.line_ids:
            missing.append(_("At least one wheelset"))
        for line in self.line_ids:
            if not line.wheelset_number:
                missing.append(_(
                    "Wheelset number of position %s (enter NA if it cannot be read)",
                    line.position,
                ))
            if not line.check_level:
                missing.append(_("EC, E1 or E2 of position %s", line.position))
            if not line.result:
                missing.append(_("OK or Not OK of position %s", line.position))
            elif line.result == "not_ok" and not line.has_damage(types_only=True):
                # The damage types tick the columns of the customer forms
                # (IS-WI section C, HUPAC, MII), a GCU code or remark alone
                # would leave them empty.
                missing.append(_(
                    "Damage type side A or B of position %s (result Not OK)",
                    line.position,
                ))
            elif line.result == "ok" and line.has_damage(types_only=True):
                missing.append(_(
                    "Position %s is OK but has damage types: set Not OK or "
                    "remove the damage", line.position,
                ))
        return missing

    def action_complete(self):
        for check in self:
            check._check_editable()
            missing = check._get_missing_info()
            if missing:
                raise UserError(
                    _("Fill in these fields before completing the JNS check:\n%s")
                    % "\n".join("- %s" % item for item in missing)
                )
            vals = {
                "state": "done",
                "completed_by_id": self.env.user.id,
                "completed_at": fields.Datetime.now(),
            }
            if not check.date:
                vals["date"] = fields.Date.context_today(check)
            check._workflow_write(vals)
            line = check.inspection_id
            if line and line.dossier_id.state not in ("closed", "cancelled"):
                line.write({
                    "work_status": "done",
                    "result": "passed" if check.result == "ok" else "failed",
                    "date_performed": check.date,
                })
            body = _("JNS check completed: %s.", dict(
                self._fields["result"]._description_selection(self.env)
            ).get(check.result))
            problems = check._get_e2_problems()
            if problems:
                body += "\n" + _("Warning:") + "\n" + "\n".join(problems)
            check.message_post(body=body)
        return True

    def action_correct(self):
        """Replace a completed record by a new, editable copy."""
        self.ensure_one()
        if self.state != "done":
            raise UserError(_("Only a completed JNS check can be corrected."))
        if self.dossier_id.state in ("closed", "cancelled"):
            raise UserError(_(
                "Dossier %s is closed or cancelled.", self.dossier_id.name,
            ))
        self._workflow_write({"state": "replaced"})
        self.flush_recordset(["state"])
        header = self.copy_data()[0]
        header.update({
            "order_id": self.order_id.id,
            "equipment_id": self.equipment_id.id,
            "lot_id": self.lot_id.id,
            "form_id": self.form_id.id,
            "replaces_id": self.id,
            "line_ids": [
                Command.create(line._get_copy_values()) for line in self.line_ids
            ],
        })
        header.pop("name", None)
        header["state"] = "progress"
        new = self.with_context(jns_check_workflow=True).create(header)
        line = new.inspection_id
        if line and line.dossier_id.state not in ("closed", "cancelled"):
            line.write({"work_status": "in_progress", "result": "pending"})
        self.message_post(body=_("Replaced by %s for a correction.", new.name))
        new.message_post(body=_("Correction of %s.", self.name))
        return new._get_form_action()

    # ------------------------------------------------------------------
    # printing
    # ------------------------------------------------------------------
    def _get_report(self):
        self.ensure_one()
        return self.form_id.report_id or self.env.ref(
            "fieldservice_jns_check.action_report_jns_rsn"
        )

    def action_print(self):
        self.ensure_one()
        return self._get_report().report_action(self)

    def action_print_preview(self):
        """Open the PDF of the chosen layout in a new browser tab."""
        self.ensure_one()
        report = self._get_report()
        return {
            "type": "ir.actions.act_url",
            "url": "/report/pdf/%s/%s" % (report.report_name, self.id),
            "target": "new",
        }

    def _get_form_action(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("JNS check"),
            "res_model": "fsm.jns.check",
            "res_id": self.id,
            "view_mode": "form",
            "views": [(False, "form")],
            "target": "current",
        }

    # Helpers for the report templates.
    def has_reason(self, code):
        self.ensure_one()
        return code in self.reason_ids.mapped("code")

    def reason_names(self):
        self.ensure_one()
        return ", ".join(self.reason_ids.mapped("name"))

    def state_label(self):
        self.ensure_one()
        return dict(self._fields["state"]._description_selection(self.env)).get(self.state)

    def report_date(self):
        self.ensure_one()
        return self.date.strftime("%d/%m/%Y") if self.date else ""

    def performer_name(self):
        self.ensure_one()
        return self.performer_id.name or ""

    def report_lang(self):
        """Language of the RSN form: the technician's, else the user's."""
        self.ensure_one()
        user = self.performer_id.partner_id.user_ids[:1]
        return (user.lang or self.performer_id.partner_id.lang
                or self.filled_by_id.lang or self.env.user.lang)

    def layout_form(self, report):
        """Layout record of the printed report (for its logo).

        The chosen layout when it uses this report, otherwise the first
        layout using it, e.g. when a layout is printed from the Print menu.
        """
        self.ensure_one()
        name = "fieldservice_jns_check.%s" % report
        if self.form_id.report_id.report_name == name:
            return self.form_id
        return self.env["fsm.jns.form"].search(
            [("report_id.report_name", "=", name)], limit=1
        )

    def iswi_texts(self):
        self.ensure_one()
        return ISWI_TEXTS.get(self.form_id.lang or "en", ISWI_TEXTS["en"])

    def iswi_defect_rows(self):
        return ISWI_DEFECT_ROWS

    def damage_lines(self):
        """Rows with damage, for the 'required actions' / remarks boxes."""
        self.ensure_one()
        return self.line_ids.filtered(lambda l: l.damage_text())

    def line_at(self, position):
        """Row of ``position`` (empty recordset if none), for fixed grids."""
        self.ensure_one()
        return self.line_ids.filtered(lambda l: l.position == position)[:1]


class FsmJnsCheckLine(models.Model):
    _name = "fsm.jns.check.line"
    _description = "JNS check wheelset"
    _order = "check_id, position, id"

    check_id = fields.Many2one(
        "fsm.jns.check", string="JNS check", required=True, ondelete="cascade", index=True,
    )
    company_id = fields.Many2one(related="check_id.company_id", store=True)
    state = fields.Selection(related="check_id.state")
    position = fields.Integer(string="Pos.", required=True)
    wheelset_number = fields.Char(string="Wheelset no.")
    wheelset_type = fields.Char(string="Wheelset type")
    check_level = fields.Selection(
        CHECK_LEVELS, string="Check type",
        help="EC: full 360° check including the wheel-rail contact area and "
        "the areas under the brake blocks.\n"
        "E1: without the wheel-rail contact area, with the areas under the "
        "brake blocks.\n"
        "E2: without the wheel-rail contact area and without the areas under "
        "the brake blocks.",
    )
    sound_test = fields.Boolean(
        string="Sound test (K)",
        help="Only when the customer (ECM) asks for it or as an extra test.",
    )
    result = fields.Selection(RESULTS, string="Result")
    damage_a_ids = fields.Many2many(
        "fsm.jns.damage.type", "fsm_jns_check_line_damage_a_rel",
        "line_id", "damage_id", string="Damage side A",
    )
    damage_b_ids = fields.Many2many(
        "fsm.jns.damage.type", "fsm_jns_check_line_damage_b_rel",
        "line_id", "damage_id", string="Damage side B",
    )
    damage_code_ids = fields.Many2many(
        "fsm.code", "fsm_jns_check_line_code_rel", "line_id", "code_id",
        string="GCU codes", domain="[('vehicle_type', '=', 'W')]",
    )
    damage_note = fields.Char(string="Damage / remark")
    diameter = fields.Float(
        string="Marked diameter (mm)", digits=(16, 1),
        help="Diameter painted on the inside of the wheel (D).",
    )
    white_stripe = fields.Selection(
        WHITE_STRIPE, string="White stripe axle box",
        help="Interrupted white stripe on the axle box (W).",
    )
    replacement_number = fields.Char(
        string="Replacement wheelset no.",
        help="Number of the wheelset fitted instead, if this wheelset was replaced.",
    )
    replacement_diameter = fields.Float(
        string="Replacement diameter (mm)", digits=(16, 1),
    )

    _sql_constraints = [
        ("position_uniq", "unique(check_id, position)",
         "Each position can be used only once per JNS check."),
        ("position_range", "CHECK(position >= 1 AND position <= 8)",
         "The position must be between 1 and 8."),
    ]

    @api.constrains("diameter", "replacement_diameter")
    def _check_positive(self):
        for line in self:
            if line.diameter < 0 or line.replacement_diameter < 0:
                raise ValidationError(_(
                    "The diameter of position %s cannot be negative.", line.position,
                ))

    @api.model
    def default_get(self, fields_list):
        values = super().default_get(fields_list)
        if "position" in fields_list and not values.get("position"):
            check = self.env["fsm.jns.check"].browse(
                self.env.context.get("default_check_id") or []
            ).exists()
            used = set(check.line_ids.mapped("position")) if check else set()
            free = [p for p in range(1, MAX_WHEELSETS + 1) if p not in used]
            values["position"] = free[0] if free else MAX_WHEELSETS
        return values

    def has_damage(self, types_only=False):
        self.ensure_one()
        if self.damage_a_ids or self.damage_b_ids:
            return True
        return not types_only and bool(self.damage_code_ids or self.damage_note)

    def has_category(self, category, side=None):
        """True when a damage of ``category`` is ticked (on ``side`` 'a'/'b')."""
        self.ensure_one()
        if side == "a":
            damages = self.damage_a_ids
        elif side == "b":
            damages = self.damage_b_ids
        else:
            damages = self.damage_a_ids | self.damage_b_ids
        return category in damages.mapped("category")

    def side_conform(self, side):
        """Side 'a' or 'b' without damage (for layouts that ask per side)."""
        self.ensure_one()
        if self.result == "ok":
            return True
        if self.result != "not_ok":
            return False
        own = self.damage_a_ids if side == "a" else self.damage_b_ids
        other = self.damage_b_ids if side == "a" else self.damage_a_ids
        return not own and bool(other)

    def damage_text(self):
        """All damage of the row as one printable text."""
        self.ensure_one()
        parts = []
        both = self.damage_a_ids & self.damage_b_ids
        if both:
            parts.append(", ".join(both.mapped("name")))
        only_a = self.damage_a_ids - both
        if only_a:
            parts.append("A: " + ", ".join(only_a.mapped("name")))
        only_b = self.damage_b_ids - both
        if only_b:
            parts.append("B: " + ", ".join(only_b.mapped("name")))
        if self.damage_code_ids:
            parts.append("GCU " + ", ".join(self.damage_code_ids.mapped("display_name")))
        if self.damage_note:
            parts.append(self.damage_note)
        return "; ".join(parts)

    def diameter_text(self):
        self.ensure_one()
        return _format_number(self.diameter) if self.diameter else ""

    def replacement_diameter_text(self):
        self.ensure_one()
        return _format_number(self.replacement_diameter) if self.replacement_diameter else ""

    def _get_copy_values(self):
        self.ensure_one()
        vals = {}
        for fname in LINE_COPY_FIELDS:
            field = self._fields[fname]
            if field.type == "many2many":
                vals[fname] = [Command.set(self[fname].ids)]
            else:
                vals[fname] = self[fname]
        return vals

    @api.model_create_multi
    def create(self, vals_list):
        if not self.env.context.get("jns_check_workflow"):
            checks = self.env["fsm.jns.check"].browse(
                [vals.get("check_id") for vals in vals_list if vals.get("check_id")]
            )
            checks._check_editable()
        lines = super().create(vals_list)
        if not self.env.context.get("jns_check_workflow"):
            lines.check_id.filtered(lambda r: r.state == "draft")._mark_in_progress()
        return lines

    def write(self, vals):
        if "check_id" in vals:
            raise UserError(_("A wheelset row cannot be moved to another JNS check."))
        self.check_id._check_editable()
        res = super().write(vals)
        self.check_id._mark_in_progress()
        return res

    def unlink(self):
        self.check_id._check_editable()
        return super().unlink()
