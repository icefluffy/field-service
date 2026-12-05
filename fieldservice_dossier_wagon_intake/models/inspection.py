# Copyright 2026 TI-Consulting
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
import json

from odoo import _, api, fields, models, Command
from odoo.exceptions import UserError, ValidationError
from odoo.osv import expression
from odoo.tools import html_escape
from odoo.tools.translate import LazyTranslate

from odoo.addons.fieldservice_equipment_stock.models.wagon_properties import (
    convert_value,
    parse_revision_date,
)

from . import load_grid as lgr

_lt = LazyTranslate(__name__)


# Component names are translatable (see i18n/*.po); the English text is the
# source and every active language gets its translation when a report is made.
ROWS = [
    ('running', _lt('Wheelset'), '21-'),
    ('running', _lt('T-piece'), '2162-'),
    ('running', _lt('Coil spring'), '231-'),
    ('running', _lt('Leaf spring'), '232-'),
    ('running', _lt('Bogie'), '22-'),
    ('running', _lt('Sliding piece'), '241-'),
    ('running', _lt('Earthing'), '2491-'),
    ('running', _lt('Axle plate'), '2323-'),
    ('frame', _lt('Flame plate'), '3141-'),
    ('frame', _lt('Towing hook'), '3151-'),
    ('frame', _lt('Inscription plate'), '3221-'),
    ('frame', _lt('Letter box'), '3222-'),
    ('body', _lt('Box'), '431-'),
    ('body', _lt('Door (box)'), '432-'),
    ('body', _lt('Open wagon body'), '441-'),
    ('body', _lt('Open wagon door'), '442-'),
    ('body', _lt('Open wagon slide'), '443-'),
    ('body', _lt('Sliding roof'), '451-'),
    ('body', _lt('Hood'), '452-'),
    ('body', _lt('Sliding roof / hood operation'), '453-'),
    ('body', _lt('Tilting roof'), '461-'),
    ('body', _lt('Sliding tilting roof'), '462-'),
    ('brake', _lt('Brake block'), '5123-'),
    ('brake', _lt('½ coupling'), '5242-'),
    ('brake', _lt('Distributor'), '5211-'),
    ('brake', _lt('Brake regulator'), '513-'),
    ('brake', _lt('Release valve (operation)'), '515-'),
    ('brake', _lt('Changeover'), '515-'),
    ('brake', _lt('End cock'), '5251-'),
    ('brake', _lt('Load-weighing valve'), '522-'),
    ('coupling', _lt('Buffer'), '611-'),
    ('coupling', _lt('Draw hook'), '6212-'),
    ('coupling', _lt('Screw coupling'), '6211-'),
    ('coupling', _lt('Sliding plate'), '6213-'),
    ('maintenance', _lt('Preventive maintenance / overhaul / painting / inscription / testing'), ''),
]
# Component names of reports made before the form was translated to English.
LEGACY_DUTCH_COMPONENTS = {
    'Wielstel': 'Wheelset',
    'T-stuk': 'T-piece',
    'Spiraalveer': 'Coil spring',
    'Bladveer': 'Leaf spring',
    'Draaistel': 'Bogie',
    'Glijstuk': 'Sliding piece',
    'Aarding': 'Earthing',
    'Asplaat': 'Axle plate',
    'Vlamplaat': 'Flame plate',
    'Sleephaak': 'Towing hook',
    'Inscriptieplaat': 'Inscription plate',
    'Brievenkast': 'Letter box',
    'Kast': 'Box',
    'Deur (kast)': 'Door (box)',
    'Bak open bak': 'Open wagon body',
    'Deur open bak': 'Open wagon door',
    'Schuif open bak': 'Open wagon slide',
    'Schuifdak': 'Sliding roof',
    'Huif': 'Hood',
    'Bediening schuifdak / huif': 'Sliding roof / hood operation',
    'Kanteldak': 'Tilting roof',
    'Schuif kanteldak': 'Sliding tilting roof',
    'Remblok': 'Brake block',
    '½-koppel': '½ coupling',
    'Verdeler': 'Distributor',
    'Remregelaar': 'Brake regulator',
    'Spuiklep (bediening)': 'Release valve (operation)',
    'Omschakeling': 'Changeover',
    'Eindkraan': 'End cock',
    'Weegklep': 'Load-weighing valve',
    'Trekhaak': 'Draw hook',
    'Schroefkoppeling': 'Screw coupling',
    'Glijplaat': 'Sliding plate',
    'Preventief onderhoud / revisie / schildering / opschrift / beproeving': 'Preventive maintenance / overhaul / painting / inscription / testing',
}
SECTIONS = [('running', 'Running gear (2)'), ('frame', 'Wagon frame (3)'),
            ('body', 'Superstructure (4)'), ('brake', 'Brake (5)'),
            ('coupling', 'Buffing and draw gear (6)'), ('maintenance', 'Maintenance / overhaul (9)')]


# Intake field -> wagon key (see fieldservice_equipment_stock): the value is
# kept on the wagon's serial number and shared with the other forms.
WAGON_FIELDS = {
    'revision_mark': 'revision_frame',
    'revision_date': 'revision_date',
    'uic': 'uic_code',
    'tare_kg': 'tare',
    'brake_inscription': 'brake_inscription',
}

# Fields the inspector must fill in before the inspection can be completed.
# Editing any of them (or a finding) moves a new report to In progress.
# Numeric fields count as empty while they are 0.
COMPLETION_FIELDS = [
    'inspection_date', 'inspector_id', 'keeper_id', 'revision_mark',
    'revision_date', 'brake_inscription', 'uic', 'customer_type', 'tare_kg',
    'handbrake_t', 'handbrake_kn', 'handbrake_percent',
    'extra', 'reason', 'maintenance_inscriptions', 'revision_plates',
    'brake_block_type', 'remarks', 'outcome_note',
]
# The load limit raster is checked on its own (see _get_load_grid_problems);
# its remarks, stars and photo are optional (a plate without stars is normal).
LOAD_GRID_FIELDS = {'load_grid', 'load_stars', 'load_photo', 'load_notes'}
INPUT_FIELDS = set(COMPLETION_FIELDS) | LOAD_GRID_FIELDS | {'line_ids', 'holder_mark'}
LINE_INPUT_FIELDS = {'check_state', 'defect', 'quantity', 'note'}
OPEN_STATES = ('draft', 'progress')


class Inspection(models.Model):
    _inherit = 'fsm.dossier.inspection'


    intake_report_ids = fields.One2many('fsm.wagon.intake', 'inspection_id', copy=False)
    is_wagon_intake = fields.Boolean(
        string="Is wagon intake",
        compute="_compute_is_wagon_intake",
    )


    @api.depends("type_id")
    def _compute_is_wagon_intake(self):
        intake_type = self.env.ref(
            "fieldservice_dossier.inspection_type_ik",
            raise_if_not_found=False,
        )
        for inspection in self:
            inspection.is_wagon_intake = bool(
                intake_type and inspection.type_id == intake_type
            )


    def action_open_wagon_intake(self):
        self.ensure_one()
        intake_type = self.env.ref('fieldservice_dossier.inspection_type_ik')
        if self.type_id != intake_type:
            raise UserError(_('This form is only for Inbound inspection.'))
        if not self.order_id:
            raise UserError(_(
                "First link a work order to the %s line (use the + button).",
                self.type_id.name,
            ))
        report = self.intake_report_ids[:1]
        if not report:
            if self.dossier_id.state in ('closed', 'cancelled'):
                raise UserError(_('This dossier is closed or cancelled.'))
            report = self.env['fsm.wagon.intake'].create({'inspection_id': self.id})
        return {'type': 'ir.actions.act_window', 'res_model': 'fsm.wagon.intake',
                'res_id': report.id, 'view_mode': 'form', 'target': 'current'}


class Order(models.Model):
    _inherit = 'fsm.order'

    has_wagon_intake = fields.Boolean(
        string="Has inbound inspection",
        compute="_compute_has_wagon_intake",
        help="True when the dossier Inbound inspection line is linked to this work order.",
    )

    wagon_intake_state = fields.Selection(
        [('draft', 'Not started'), ('progress', 'In progress'), ('done', 'Completed')],
        string="Inbound inspection status",
        compute="_compute_has_wagon_intake",
        help="Status of the inbound inspection report; colours the button on the work order.",
    )

    @api.depends("inspection_ids.type_id", "inspection_ids.intake_report_ids.state")
    def _compute_has_wagon_intake(self):
        intake_type = self.env.ref(
            "fieldservice_dossier.inspection_type_ik", raise_if_not_found=False,
        )
        for order in self:
            lines = order.inspection_ids.filtered(
                lambda line: intake_type and line.type_id == intake_type
            )
            order.has_wagon_intake = bool(lines)
            report = lines.intake_report_ids[:1]
            order.wagon_intake_state = report.state or ('draft' if lines else False)

    def action_open_wagon_intake(self):
        self.ensure_one()
        intake_type = self.env.ref('fieldservice_dossier.inspection_type_ik')
        line = self.inspection_ids.filtered(lambda x: x.type_id == intake_type)
        if not line:
            raise UserError(_('First link the dossier Inbound inspection line to this FSM order.'))
        return line.action_open_wagon_intake()


class Intake(models.Model):
    _name = 'fsm.wagon.intake'
    _description = 'Inbound wagon inspection'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'name'


    # Not stored: the title follows the language of whoever views the report.
    name = fields.Char(compute='_compute_name', search='_search_name')
    inspection_id = fields.Many2one('fsm.dossier.inspection', required=True, ondelete='restrict', copy=False)
    dossier_id = fields.Many2one(related='inspection_id.dossier_id', store=True)
    equipment_id = fields.Many2one(related='inspection_id.equipment_id', store=True)
    order_id = fields.Many2one(related='inspection_id.order_id')
    company_id = fields.Many2one(related='inspection_id.company_id', store=True)
    state = fields.Selection([('draft', 'Not started'), ('progress', 'In progress'),
        ('done', 'Completed')],
        default='draft', required=True, readonly=True, tracking=True, copy=False)
    inspection_date = fields.Date(default=fields.Date.context_today, required=True)
    inspector_id = fields.Many2one('res.users', default=lambda self: self.env.user, required=True)
    recorded_by = fields.Many2one('res.users', readonly=True, copy=False)
    recorded_at = fields.Datetime(readonly=True, copy=False)
    holder_mark = fields.Char(string='Keeper (old text)')
    keeper_id = fields.Many2one(
        'res.partner', string='Keeper', compute='_compute_wagon_data',
        inverse='_inverse_keeper_id', store=True, readonly=False,
        help="Synchronised with the wagon's Managed By field.")
    revision_mark = fields.Char(
        string='Revision frame / REV', compute='_compute_wagon_data',
        inverse='_inverse_wagon_properties', store=True, readonly=False,
        help="As written in the wagon's revision frame, e.g. 9R-AP-29.06.20. "
        "Shared with the wagon and its other forms.")
    revision_date = fields.Date(
        string='Revision date', compute='_compute_wagon_data',
        inverse='_inverse_wagon_properties', store=True, readonly=False,
        help="Filled in from the date in the revision frame. "
        "Shared with the wagon and its other forms.")
    brake_inscription = fields.Char(
        string='Brake inscription', compute='_compute_wagon_data',
        inverse='_inverse_wagon_properties', store=True, readonly=False,
        help="Shared with the wagon's brake inscription and its other forms.")
    uic = fields.Char(
        string='UIC', compute='_compute_wagon_data',
        inverse='_inverse_wagon_properties', store=True, readonly=False,
        help="Shared with the wagon's UIC code and its other forms.")
    customer_type = fields.Char(string='Customer type')
    tare_kg = fields.Float(
        string='Tare (kg)', compute='_compute_wagon_data',
        inverse='_inverse_wagon_properties', store=True, readonly=False,
        help="Shared with the wagon's tare and its other forms.")
    handbrake_t = fields.Float(string='Handbrake (t)')
    handbrake_kn = fields.Float(string='Handbrake (kN)')
    handbrake_percent = fields.Float(string='Handbrake (%)')
    # Load limit raster: the plate on the side wall, see models/load_grid.py.
    load_grid = fields.Json(
        string='Load limit raster', copy=False,
        help="Line categories (columns), speed rows and the maximum load in "
        "tonnes, as shown on the plate. Merged cells hold one value.")
    load_stars = fields.Selection(
        lgr.STAR_SELECTION, string='Stars next to the raster', default='0',
        help="Stars after the raster: the wagon runs well enough for a higher "
        "speed, but its brake is not approved for it.")
    load_photo = fields.Image(
        string='Photo of the load limit raster', max_width=1920, max_height=1920,
        attachment=True, copy=False)
    load_notes = fields.Text(string='Load limit raster - additions / remarks')
    load_grid_issues = fields.Html(
        string='Load limit raster checks', compute='_compute_load_grid_issues',
        sanitize=False)
    load_grid_has_errors = fields.Boolean(compute='_compute_load_grid_issues')
    load_grid_summary = fields.Text(
        string='Load limit raster (text)', compute='_compute_load_grid_issues')
    extra = fields.Text(string='Extra')
    reason = fields.Text(string='Label information / probable cause')
    maintenance_inscriptions = fields.Text(string='Preventive maintenance signage (PMB, F24, VSP, ...)')
    revision_plates = fields.Selection([('yes','Yes'),('no','No'),('na','Not applicable')],
        string='Overhaul wagon: VPI base plate / overhaul plates present?')
    brake_block_type = fields.Char(string='Brake block type / size',
        help='Paper: 320 / 250 mm; cast iron / C810 / J816 / J816M / J838 / Abex / Cobra / LL. Check transcription.')
    remarks = fields.Text(string='Remarks')
    outcome_note = fields.Text(string='Conclusion')
    line_ids = fields.One2many('fsm.wagon.intake.line', 'report_id', string='Findings', copy=False)
    source_reference = fields.Char(default='FG04-01_90-01.04 — Revision 02 — 06/05/24', readonly=True)


    _sql_constraints = [('inspection_unique', 'unique(inspection_id)', 'Only one intake report per inspection.')]


    @api.depends('state', 'equipment_id.managed_by_id',
                 'equipment_id.lot_id.lot_properties')
    def _compute_wagon_data(self):
        # The wagon's serial number is the source of truth while the report
        # is open. Completed reports keep the values they were recorded with.
        # A value is only kept locally when the wagon has no such property.
        for r in self:
            if r.state not in OPEN_STATES:
                r.keeper_id = r.keeper_id
                for fname in WAGON_FIELDS:
                    r[fname] = r[fname]
                continue
            r.keeper_id = r.equipment_id.managed_by_id or r.keeper_id
            lot = r.equipment_id.lot_id
            values = lot._get_wagon_values() if lot.product_id else {}
            for fname, key in WAGON_FIELDS.items():
                if key in values:
                    value = convert_value(values[key], r._fields[fname].type)
                    r[fname] = value or False
                else:
                    r[fname] = r[fname]

    def _inverse_keeper_id(self):
        for r in self:
            if r.equipment_id and r.keeper_id and r.equipment_id.managed_by_id != r.keeper_id:
                r.equipment_id.managed_by_id = r.keeper_id

    def _inverse_wagon_properties(self):
        for r in self:
            lot = r.equipment_id.lot_id
            if r.state not in OPEN_STATES or not lot:
                continue
            lot._set_wagon_values({key: r[fname] for fname, key in WAGON_FIELDS.items()})

    def _resync_wagon_data(self):
        """Read the wagon values again (e.g. a date derived from the frame)."""
        records = self.filtered(lambda r: r.state in OPEN_STATES)
        if not records:
            return
        fnames = list(WAGON_FIELDS)
        for fname in fnames:
            self.env.add_to_compute(self._fields[fname], records)
        records._recompute_recordset(fnames)

    @api.onchange('revision_mark')
    def _onchange_revision_mark(self):
        for r in self:
            revision_date = parse_revision_date(r.revision_mark)
            if revision_date:
                r.revision_date = revision_date

    @api.depends('load_grid', 'load_stars')
    @api.depends_context('lang')
    def _compute_load_grid_issues(self):
        # Shown live under the raster while typing. Empty cells are not
        # shown here; the Complete button lists them.
        for r in self:
            grid = lgr.normalize(r.load_grid)
            if not grid or lgr.is_empty(grid):
                r.load_grid_summary = False
                r.load_grid_issues = False
                r.load_grid_has_errors = False
                continue
            r.load_grid_summary = lgr.summary(grid, r.load_stars)
            _incomplete, errors, warnings = lgr.check(grid, r.load_stars, r.env)
            items = [('danger', e) for e in errors] + [('warning', w) for w in warnings]
            r.load_grid_has_errors = bool(errors)
            r.load_grid_issues = ''.join(
                '<div class="alert alert-%s py-1 px-2 mb-1 small" role="alert">%s</div>'
                % (kind, html_escape(message)) for kind, message in items) or False

    def _get_load_grid_problems(self):
        """Messages that block the completion of the inspection."""
        self.ensure_one()
        grid = lgr.normalize(self.load_grid)
        if not grid or lgr.is_empty(grid):
            return [self._fields['load_grid']._description_string(self.env)]
        incomplete, errors, _warnings = lgr.check(grid, self.load_stars, self.env)
        return incomplete + errors

    def _get_missing_info(self):
        """Return the labels of the fields and findings that are still empty."""
        self.ensure_one()
        missing = [
            self._fields[fname]._description_string(self.env)
            for fname in COMPLETION_FIELDS
            if not self[fname]
        ]
        missing += self._get_load_grid_problems()
        pending = self.line_ids.filtered(lambda l: l.check_state == 'pending')
        if not self.line_ids:
            missing.append(_('Findings'))
        elif pending:
            missing.append(_('Findings: %(count)s component(s) not assessed (%(names)s)') % {
                'count': len(pending),
                'names': ', '.join(pending.mapped('component')),
            })
        return missing


    @api.depends('equipment_id', 'dossier_id')
    @api.depends_context('lang')
    def _compute_name(self):
        label = self.env._('Inbound inspection')
        for r in self:
            r.name = '%s - %s - %s' % (
                label, r.equipment_id.display_name or '', r.dossier_id.display_name or '')

    @api.depends('name')
    @api.depends_context('lang')
    def _compute_display_name(self):
        for r in self:
            r.display_name = r.name

    def _search_name(self, operator, value):
        # The title is built from the wagon and the dossier, so search on those.
        if not isinstance(value, str):
            return [('id', '=', 0)] if operator not in expression.NEGATIVE_TERM_OPERATORS else []
        if operator in expression.NEGATIVE_TERM_OPERATORS:
            return ['&', ('equipment_id', operator, value), ('dossier_id', operator, value)]
        return ['|', ('equipment_id', operator, value), ('dossier_id', operator, value)]


    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            line = self.env['fsm.dossier.inspection'].browse(vals.get('inspection_id'))
            if line.type_id != self.env.ref('fieldservice_dossier.inspection_type_ik'):
                raise ValidationError(_('An intake report requires an Inbound inspection.'))
            if line.dossier_id.state in ('closed', 'cancelled'):
                raise UserError(_('Dossier is closed or cancelled.'))
            if vals.get('state', 'draft') != 'draft' or vals.get('recorded_by') or vals.get('recorded_at'):
                raise UserError(_('Use the workflow buttons.'))
            if vals.get('load_grid'):
                vals['load_grid'] = lgr.normalize(vals['load_grid'])
            vals['line_ids'] = [Command.create({'section': s, 'component': c._source, 'code': code, 'sequence': i * 10})
                                for i, (s, c, code) in enumerate(ROWS, 1)]
        reports = super().create(vals_list)
        reports.line_ids._set_component_translations()
        return reports


    def _check_editable(self):
        for r in self:
            if r.dossier_id.state in ('closed', 'cancelled'):
                raise UserError(_('Dossier is closed or cancelled.'))
            if r.state not in OPEN_STATES:
                raise UserError(_('Reopen the report before changing it.'))


    def write(self, vals):
        if {'state', 'recorded_by', 'recorded_at', 'inspection_id'} & set(vals):
            raise UserError(_('Use the workflow buttons; the linked inspection cannot be changed.'))
        self._check_editable()
        if vals.get('load_grid'):
            vals = dict(vals, load_grid=lgr.normalize(vals['load_grid']))
        if INPUT_FIELDS & set(vals):
            self._mark_in_progress()
        res = super().write(vals)
        if set(WAGON_FIELDS) & set(vals):
            self._resync_wagon_data()
        return res


    def _mark_in_progress(self):
        """Move reports that are not started yet to In progress."""
        todo = self.filtered(lambda r: r.state == 'draft')
        if todo:
            todo._workflow_write({'state': 'progress'})
            todo.inspection_id.write({'work_status': 'in_progress', 'result': 'pending'})


    def _workflow_write(self, vals):
        return super(Intake, self).write(vals)


    def action_start(self):
        self._check_editable()
        self._mark_in_progress()


    def action_complete(self):
        """Complete the inspection once every field and finding is filled in.

        An inbound wagon is always damaged, so there is no pass/fail outcome:
        the dossier line is marked done with result Not applicable, which the
        dossier approval accepts.
        """
        for r in self:
            r._check_editable()
            missing = r._get_missing_info()
            if missing:
                raise UserError(
                    _('Fill in all fields before completing the inspection. Still missing:\n%s')
                    % '\n'.join('- %s' % m for m in missing))
            r.inspection_id.write({'work_status': 'done', 'result': 'na',
                                   'date_performed': r.inspection_date,
                                   'note': r.outcome_note})
            r._workflow_write({'state': 'done', 'recorded_by': self.env.user.id,
                               'recorded_at': fields.Datetime.now()})
            r.message_post(body=_('Inbound inspection completed.'))


    def action_reopen(self):
        for r in self:
            if r.dossier_id.state in ('closed', 'cancelled'):
                raise UserError(_('Dossier is closed or cancelled.'))
            if r.state in OPEN_STATES:
                raise UserError(_('This report is not completed.'))
            r.inspection_id.write({'work_status':'in_progress','result':'pending'})
            r._workflow_write({'state':'progress', 'recorded_by':False, 'recorded_at':False})
            r.message_post(body=_('Report reopened; complete it again when finished.'))


class IntakeLine(models.Model):
    _name = 'fsm.wagon.intake.line'
    _description = 'Inbound inspection component'
    _order = 'sequence,id'
    report_id = fields.Many2one('fsm.wagon.intake', required=True, ondelete='cascade')
    company_id = fields.Many2one(related='report_id.company_id', store=True)
    sequence = fields.Integer(default=500)
    section = fields.Selection(SECTIONS, required=True)
    component = fields.Char(string='Component', required=True, translate=True)
    code = fields.Char(string='Group / Code')
    check_state = fields.Selection([('pending','Not assessed'),('ok','OK'),('defect','Defect'),('na','Not applicable')], default='pending', required=True, string='Assessment')
    defect = fields.Text(string='Defect / finding')
    quantity = fields.Integer(string='Quantity', default=0)
    note = fields.Char(string='Explanation')


    def _set_component_translations(self):
        """Fill every active language with the translation of the template row.

        Lines are matched on their English text (or the original Dutch text of
        reports made before the form was translated); lines whose component was
        typed in by hand are left alone.

        Written in SQL on purpose: the translations are not user input, so the
        edit lock (closed dossier / completed report) must not block them.
        """
        if not self:
            return
        langs = [code for code, _name in self.env['res.lang'].get_installed()]
        by_source = {}
        for _section, label, _code in ROWS:
            values = {lang: label._translate(lang) for lang in langs}
            values['en_US'] = label._source
            by_source[label._source] = values
        by_source.update({nl: by_source[en] for nl, en in LEGACY_DUTCH_COMPONENTS.items()})
        self.flush_recordset(['component'])
        self.env.cr.execute(
            "SELECT id, component->>'en_US' FROM fsm_wagon_intake_line WHERE id IN %s",
            [tuple(self.ids)])
        for line_id, stored in self.env.cr.fetchall():
            values = by_source.get(stored)
            if values:
                self.env.cr.execute(
                    "UPDATE fsm_wagon_intake_line SET component = %s WHERE id = %s",
                    [json.dumps(values), line_id])
        self.invalidate_recordset(['component'])

    @api.constrains('quantity','check_state','defect')
    def _check_defect(self):
        for l in self:
            if l.quantity < 0:
                raise ValidationError(_('Quantity cannot be negative.'))
            if l.check_state == 'defect' and (not l.defect or l.quantity < 1):
                raise ValidationError(_('For a defect, enter its description and a quantity of at least 1.'))


    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            self.env['fsm.wagon.intake'].browse(vals.get('report_id'))._check_editable()
        return super().create(vals_list)


    def write(self, vals):
        reports = self.mapped('report_id')
        reports._check_editable()
        if 'report_id' in vals:
            raise UserError(_('You cannot move findings to another report.'))
        if LINE_INPUT_FIELDS & set(vals):
            reports._mark_in_progress()
        return super().write(vals)


    def unlink(self):
        raise UserError(_('Keep the template rows; use Not applicable instead of deleting.'))