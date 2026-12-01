# Copyright 2026 TI-Consulting
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
from datetime import date

from odoo.exceptions import UserError
from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestWheelsetReport(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        env = cls.env
        partner = env.ref("base.main_partner")
        loc = env["fsm.location"].create({
            "name": "Depot", "owner_id": partner.id, "customer_id": partner.id})
        cls.eq = env["fsm.equipment"].create({
            "name": "Wagon WSR test", "location_id": loc.id,
            "current_location_id": loc.id})
        cls.order = env["fsm.order"].create({
            "location_id": loc.id, "equipment_id": cls.eq.id})

    def _report(self):
        Report = self.env["fsm.wheelset.report"]
        report = Report.create(Report._prepare_from_order(self.order))
        report.write({
            "instruments": "MW0069",
            "spring_type": "leaf",
            "line_ids": [(0, 0, {
                "position": 1, "wheelset_number": "WS1", "wheelset_type": "A",
                "ton": 22.5, "is_type": "is3", "is_date": "04.08",
                "is1_date": "04.09", "is1_place": "201", "il_date": "05.10",
                "il_place": "975", "fault_class": "W1", "grease": "D2",
            })],
        })
        return report

    def test_date_is_completion_day(self):
        report = self._report()
        self.assertFalse(report.date)
        report.action_complete()
        self.assertEqual(report.date, date.today())
        wheelset = self.eq.wheelset_ids.filtered(lambda w: w.position == 1)
        self.assertEqual(wheelset.last_input_date, date.today())

    def test_entered_date_is_kept(self):
        report = self._report()
        report.date = date(2026, 1, 15)
        report.action_complete()
        self.assertEqual(report.date, date(2026, 1, 15))

    def test_wagon_gets_latest_values_and_y_b(self):
        report = self._report()
        report.action_complete()
        wheelset = self.eq.wheelset_ids.filtered(lambda w: w.position == 1)
        self.assertEqual(wheelset.serial_number, "WS1")
        self.assertEqual(wheelset.ton, "22.5")
        self.assertEqual(wheelset.y_b, "y")

    def test_y_b_coil_spring(self):
        report = self._report()
        report.write({"spring_type": "coil"})
        report.action_complete()
        self.assertEqual(self.eq.wheelset_ids[:1].y_b, "b")

    def test_spring_type_required_and_exclusive(self):
        report = self._report()
        report.spring_type = False
        with self.assertRaises(UserError):
            report.action_complete()
        report.spring_type = "coil"
        self.assertTrue(report.coil_spring)
        self.assertFalse(report.leaf_spring)

    def test_correction_keeps_new_columns(self):
        report = self._report()
        report.action_complete()
        action = report.action_correct()
        new = self.env["fsm.wheelset.report"].browse(action["res_id"])
        line = new.line_ids
        self.assertEqual(
            (line.is_type, line.is1_date, line.is1_place, line.il_date,
             line.il_place, line.fault_class, line.grease),
            ("is3", "04.09", "201", "05.10", "975", "W1", "D2"),
        )
        # The corrected record keeps the date of the original.
        self.assertEqual(new.date, report.date)

    def test_pdf_renders_new_columns(self):
        report = self._report()
        html = self.env["ir.actions.report"]._render_qweb_html(
            "fieldservice_wheelset_report.report_wheelset_report", report.ids,
        )[0].decode()
        for text in ("IS3 04.08", "Workshop IL", "Fault class", "975", "W1", "D2"):
            self.assertIn(text, html)
