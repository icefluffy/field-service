# Copyright 2026 TI-Consulting
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
from odoo.exceptions import UserError, ValidationError
from odoo.tests import TransactionCase, new_test_user, tagged


@tagged("post_install", "-at_install")
class TestBrakeTest(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        env = cls.env
        partner = env.ref("base.main_partner")
        loc = env["fsm.location"].create({
            "name": "Depot RT", "owner_id": partner.id, "customer_id": partner.id})
        cls.eq = env["fsm.equipment"].create({
            "name": "Wagon RT test", "location_id": loc.id,
            "current_location_id": loc.id,
        })
        cls.dossier = env["fsm.dossier"].create({
            "equipment_id": cls.eq.id, "location_id": loc.id,
            "customer_id": partner.id, "customer_reference": "PO-778",
        })
        cls.rt_type = env.ref("fieldservice_brake_test.inspection_type_brake_test")
        cls.line = env["fsm.dossier.inspection"].create({
            "dossier_id": cls.dossier.id, "type_id": cls.rt_type.id,
        })
        cls.tech_user = new_test_user(
            env, login="rt_tech", groups="fieldservice.group_fsm_user")
        cls.validator = new_test_user(
            env, login="rt_validator",
            groups="fieldservice_brake_test.group_brake_test_validator")
        cls.person = env["fsm.person"].create({
            "name": "Tech RT", "partner_id": cls.tech_user.partner_id.id})
        cls.order = env["fsm.order"].create({
            "location_id": loc.id, "equipment_id": cls.eq.id,
            "dossier_id": cls.dossier.id, "person_id": cls.person.id,
        })
        cls.line.order_id = cls.order
        cls.br2 = env.ref("fieldservice_brake_test.brake_test_type_br2")
        cls.device = env["fsm.brake.test.device"].create({
            "name": "Remproeftoestel", "serial_number": "1567815-7620"})

    def _test(self):
        action = self.line.action_open_brake_test()
        return self.env["fsm.brake.test"].browse(action["res_id"])

    def _measure(self, test, code):
        mtype = self.env.ref("fieldservice_brake_test.brake_test_measure_" + code)
        return test.measure_line_ids.filtered(lambda l: l.measure_type_id == mtype)

    def _fill(self, test, work_result="ok"):
        test.write({"test_type_id": self.br2.id, "device_ids": [(6, 0, self.device.ids)]})
        test.work_line_ids.write({"result": "ok"})
        if work_result != "ok":
            test.work_line_ids[0].result = work_result
        self._measure(test, "t1").write({"nominal": 3.8, "measured": 3.85})

    def test_prefill(self):
        self.assertTrue(self.line.is_brake_test)
        self.assertEqual(
            self.line.brake_test_form_id,
            self.env.ref("fieldservice_brake_test.brake_test_form_rsn"))
        test = self._test()
        self.assertEqual(test.state, "draft")
        self.assertEqual(test.customer_reference, "PO-778")
        self.assertEqual(test.performer_id, self.person)
        self.assertEqual(len(test.work_line_ids), 12)
        self.assertEqual(len(test.measure_line_ids), 28)
        self.assertEqual(self._measure(test, "hl").nominal, 5.0)
        self.assertEqual(self.order.brake_test_state, "open")
        self.assertEqual(self.line.action_open_brake_test()["res_id"], test.id)

    def test_limits_and_proposal(self):
        test = self._test()
        t1 = self._measure(test, "t1")
        t1.nominal = 3.8
        self.assertAlmostEqual(t1.min_value, 3.6)
        self.assertAlmostEqual(t1.max_value, 4.0)
        c1 = self._measure(test, "c1e")
        c1.nominal = 1.2
        self.assertAlmostEqual(c1.min_value, 1.05)
        self.assertAlmostEqual(c1.max_value, 1.4)
        fill = self._measure(test, "fill_g1")
        self.assertEqual((fill.min_value, fill.max_value), (18.0, 30.0))
        # Min / max can be changed.
        fill.max_value = 35
        fill.measured = 33
        self.assertFalse(fill.out_of_range)
        t1.measured = 4.3
        self.assertTrue(t1.out_of_range)
        self.assertEqual(test.state, "progress")
        self.assertEqual(test.result_proposal, "not_ok")
        # Rows without a measured value are not printed.
        self.assertEqual(test.printed_measure_lines(), t1 | fill)

    def test_not_done_only_mobile(self):
        test = self._test()
        greased = test.work_line_ids.filtered("mobile_skip")[:1]
        greased.result = "not_done"
        with self.assertRaises(ValidationError):
            test.work_line_ids.filtered(lambda l: not l.mobile_skip)[:1].result = "not_done"

    def test_ok_despite_deviation_needs_reason(self):
        test = self._test()
        self._fill(test, work_result="not_ok")
        test.result = "ok"
        with self.assertRaises(UserError):
            test.action_complete()
        test.result_note = "Repaired and tested again"
        test.action_complete()
        self.assertEqual(test.state, "done")

    def test_complete_validate_flow(self):
        test = self._test()
        self._fill(test)
        test.action_complete()
        self.assertEqual(test.result, "ok")
        self.assertEqual(test.state, "done")
        self.assertTrue(test.date)
        # Completed but not yet validated: the dossier line stays in progress.
        self.assertEqual(self.line.work_status, "in_progress")
        with self.assertRaises(UserError):
            test.write({"note": "x"})
        # The performer cannot validate his own test, also not as validator.
        self.tech_user.groups_id |= self.env.ref(
            "fieldservice_brake_test.group_brake_test_validator")
        with self.assertRaises(UserError):
            test.with_user(self.tech_user).action_validate()
        # Without the group: no validation.
        other = new_test_user(self.env, login="rt_other",
                              groups="fieldservice.group_fsm_user")
        with self.assertRaises(UserError):
            test.with_user(other).action_validate()
        test.with_user(self.validator).action_validate()
        self.assertEqual(test.state, "validated")
        self.assertEqual(test.validated_by_id, self.validator)
        self.assertEqual(self.line.work_status, "done")
        self.assertEqual(self.line.result, "passed")
        self.assertEqual(self.order.brake_test_state, "done")

    def test_reject(self):
        test = self._test()
        self._fill(test)
        test.action_complete()
        wizard = self.env["fsm.brake.test.reject"].with_user(self.validator).create({
            "test_id": test.id, "reason": "T1 opnieuw meten"})
        wizard.action_reject()
        self.assertEqual(test.state, "progress")
        self.assertEqual(test.reject_reason, "T1 opnieuw meten")
        test.note = "Opnieuw gemeten"

    def test_correct_and_previous_values(self):
        test = self._test()
        self._fill(test)
        test.action_complete()
        test.with_user(self.validator).action_validate()
        action = test.action_correct()
        new = self.env["fsm.brake.test"].browse(action["res_id"])
        self.assertEqual(test.state, "replaced")
        self.assertEqual(new.replaces_id, test)
        self.assertEqual(new.state, "progress")
        self.assertEqual(self._measure(new, "t1").measured, 3.85)
        # A next test of the same wagon proposes the nominal values.
        order2 = self.order.copy({"dossier_id": self.dossier.id})
        Test = self.env["fsm.brake.test"]
        test2 = Test.with_context(brake_test_workflow=True).create(
            Test._prepare_from_order(order2))
        self.assertEqual(self._measure(test2, "t1").nominal, 3.8)
        self.assertFalse(self._measure(test2, "t1").measured)

    def test_report_renders(self):
        test = self._test()
        self._fill(test)
        html = self.env["ir.actions.report"]._render_qweb_html(
            "fieldservice_brake_test.action_report_brake_test_rsn", test.ids)[0]
        self.assertIn(b"FG04-01_03-03.01", html)
        self.assertIn(b"Remtestprotocol volgens VPI", html)
