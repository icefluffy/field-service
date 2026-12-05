# Copyright 2026 TI-Consulting
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
from datetime import date

from odoo.exceptions import UserError
from odoo.tests import TransactionCase, tagged

REPORTS = ("rsn", "lineas", "iswi", "mii", "hupac")


@tagged("post_install", "-at_install")
class TestJnsCheck(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        env = cls.env
        partner = env.ref("base.main_partner")
        cls.customer = env["res.partner"].create({"name": "Lineas Test NV"})
        loc = env["fsm.location"].create({
            "name": "Depot", "owner_id": partner.id, "customer_id": partner.id})
        cls.eq = env["fsm.equipment"].create({
            "name": "Wagon JNS test", "location_id": loc.id,
            "current_location_id": loc.id,
            "wheelset_ids": [
                (0, 0, {"position": 1, "serial_number": "WS1", "wheelset_type": "BA004"}),
                (0, 0, {"position": 2, "serial_number": "WS2", "wheelset_type": "BA004"}),
            ],
        })
        cls.dossier = env["fsm.dossier"].create({
            "equipment_id": cls.eq.id, "location_id": loc.id,
            "customer_id": cls.customer.id,
        })
        cls.jns_type = env.ref("fieldservice_jns_check.inspection_type_jns")
        cls.line = env["fsm.dossier.inspection"].create({
            "dossier_id": cls.dossier.id, "type_id": cls.jns_type.id,
        })
        cls.person = env["fsm.person"].create({"name": "Tech JNS"})
        cls.order = env["fsm.order"].create({
            "location_id": loc.id, "equipment_id": cls.eq.id,
            "dossier_id": cls.dossier.id, "person_id": cls.person.id,
        })
        cls.line.order_id = cls.order
        cls.reason = env.ref("fieldservice_jns_check.jns_reason_brake_blocks")
        cls.crack = env.ref("fieldservice_jns_check.jns_damage_tread_single")

    def _check(self):
        action = self.line.action_open_jns_check()
        check = self.env["fsm.jns.check"].browse(action["res_id"])
        return check

    def _fill(self, check, result2="ok"):
        check.write({"reason_ids": [(6, 0, self.reason.ids)]})
        l1, l2 = check.line_ids.sorted("position")
        l1.write({"check_level": "ec", "result": "ok", "diameter": 866,
                  "white_stripe": "removed"})
        vals = {"check_level": "e1", "result": result2}
        if result2 == "not_ok":
            vals.update(damage_a_ids=[(6, 0, self.crack.ids)],
                        replacement_number="WS9")
        l2.write(vals)

    def test_line_recognised_and_layout_by_customer(self):
        self.assertTrue(self.line.is_jns_check)
        self.assertEqual(
            self.line.jns_form_id, self.env.ref("fieldservice_jns_check.jns_form_lineas"))

    def test_prefill_from_wagon(self):
        check = self._check()
        self.assertEqual(check.state, "draft")
        self.assertEqual(check.line_ids.mapped("wheelset_number"), ["WS1", "WS2"])
        self.assertEqual(check.form_id, self.line.jns_form_id)
        # The technician of the work order is the performer.
        self.assertEqual(check.performer_id, self.person)
        self.assertEqual(self.order.jns_check_state, "open")
        self.assertIn(check, self.eq.jns_check_ids)
        # Opening again returns the same record.
        self.assertEqual(self.line.action_open_jns_check()["res_id"], check.id)

    def test_complete_ok_sets_dossier_line(self):
        check = self._check()
        self._fill(check)
        self.assertEqual(self.line.work_status, "in_progress")
        check.action_complete()
        self.assertEqual(check.state, "done")
        self.assertEqual(check.date, date.today())
        self.assertEqual((self.line.work_status, self.line.result), ("done", "passed"))
        self.assertEqual(self.order.jns_check_state, "done")
        with self.assertRaises(UserError):
            check.note = "locked"

    def test_not_ok_requires_damage_and_fails_line(self):
        check = self._check()
        self._fill(check)
        check.line_ids[1].result = "not_ok"
        with self.assertRaises(UserError):
            check.action_complete()
        # A remark alone is not enough: the damage type ticks the customer forms.
        check.line_ids[1].damage_note = "Crack on the tread"
        with self.assertRaises(UserError):
            check.action_complete()
        check.line_ids[1].damage_a_ids = self.crack
        check.action_complete()
        self.assertEqual(self.line.result, "failed")
        self.assertEqual(check.replaced_wheelset_count, 0)

    def test_e2_warning(self):
        check = self._check()
        self._fill(check)
        self.assertFalse(check.e2_warning)
        check.line_ids[0].check_level = "e2"
        self.assertTrue(check.e2_warning)

    def test_layout_follows_line_and_stays_editable(self):
        check = self._check()
        self._fill(check)
        check.action_complete()
        mii = self.env.ref("fieldservice_jns_check.jns_form_mii")
        check.form_id = mii
        self.assertEqual(self.line.jns_form_id, mii)
        action = self.line.action_print_jns_check()
        self.assertIn("report_jns_mii", action["url"])

    def test_correction(self):
        check = self._check()
        self._fill(check, "not_ok")
        check.action_complete()
        new = self.env["fsm.jns.check"].browse(check.action_correct()["res_id"])
        self.assertEqual(check.state, "replaced")
        self.assertEqual(new.line_ids[1].replacement_number, "WS9")
        self.assertEqual(new.line_ids[1].damage_a_ids, self.crack)

    def test_all_layouts_render(self):
        check = self._check()
        self._fill(check, "not_ok")
        texts = {
            "rsn": "FG04-01_03-01.03",
            "lineas": "White markings removed",
            "iswi": "IS-WI",
            "mii": "Overhaul and Control Report",
            "hupac": "Radsatznummer",
        }
        for code in REPORTS:
            html = self.env["ir.actions.report"]._render_qweb_html(
                "fieldservice_jns_check.report_jns_%s" % code, check.ids,
            )[0].decode()
            self.assertIn(texts[code], html)
            self.assertIn("WS2", html)
        for lang, word in (("fr", "Essieu"), ("de", "Radsatz"), ("en", "Wheelset")):
            check.form_id = self.env.ref("fieldservice_jns_check.jns_form_iswi_%s" % lang)
            html = self.env["ir.actions.report"]._render_qweb_html(
                "fieldservice_jns_check.report_jns_iswi", check.ids,
            )[0].decode()
            self.assertIn(word, html)
