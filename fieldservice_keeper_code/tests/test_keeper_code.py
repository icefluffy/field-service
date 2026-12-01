# Copyright 2026 TI-Consulting
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
from odoo.exceptions import ValidationError
from odoo.tests import Form, TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestKeeperCode(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        env = cls.env
        partner = env.ref("base.main_partner")
        cls.keeper_a = env["res.partner"].create({"name": "Keeper A", "is_company": True})
        cls.keeper_b = env["res.partner"].create({"name": "Keeper B", "is_company": True})
        Code = env["fsm.keeper.code"]
        cls.a1 = Code.create({"name": " ka1 ", "partner_id": cls.keeper_a.id})
        cls.a2 = Code.create({"name": "KA2", "partner_id": cls.keeper_a.id})
        cls.b1 = Code.create({"name": "KB1", "partner_id": cls.keeper_b.id})
        cls.loc = env["fsm.location"].create({
            "name": "Depot", "owner_id": partner.id, "customer_id": partner.id})
        cls.eq = env["fsm.equipment"].create({
            "name": "Wagon keeper test", "location_id": cls.loc.id,
            "current_location_id": cls.loc.id})

    def _intake(self):
        dossier = self.env["fsm.dossier"].create({
            "equipment_id": self.eq.id, "location_id": self.loc.id})
        ik = self.env.ref("fieldservice_dossier.inspection_type_ik")
        line = dossier.inspection_ids.filtered(lambda l: l.type_id == ik) or \
            self.env["fsm.dossier.inspection"].create(
                {"dossier_id": dossier.id, "type_id": ik.id})
        return self.env["fsm.wagon.intake"].create({"inspection_id": line.id})

    def test_code_is_normalised_and_unique_per_keeper(self):
        self.assertEqual(self.a1.name, "KA1")
        self.assertEqual(self.keeper_a.keeper_code_ids, self.a1 | self.a2)

    def test_wagon_code_sets_keeper(self):
        self.eq.keeper_code_id = self.b1
        self.assertEqual(self.eq.managed_by_id, self.keeper_b)
        # Another keeper clears a code of the old keeper.
        self.eq.managed_by_id = self.keeper_a
        self.assertFalse(self.eq.keeper_code_id)
        with self.assertRaises(ValidationError):
            self.eq.write({"keeper_code_id": self.b1.id, "managed_by_id": self.keeper_a.id})

    def test_wagon_form_onchange(self):
        eq = self.env["fsm.equipment"].new({"name": "New wagon"})
        eq.keeper_code_id = self.a2
        eq._onchange_keeper_code_id()
        self.assertEqual(eq.managed_by_id, self.keeper_a)
        eq.managed_by_id = self.keeper_b
        eq._onchange_managed_by_keeper_code()
        self.assertFalse(eq.keeper_code_id)

    def test_intake_code_fills_keeper_and_wagon(self):
        intake = self._intake()
        with Form(intake) as form:
            form.keeper_code_id = self.b1
            self.assertEqual(form.keeper_id, self.keeper_b)
        self.assertEqual(self.eq.keeper_code_id, self.b1)
        self.assertEqual(self.eq.managed_by_id, self.keeper_b)
        # The wagon's code shows on the open intake.
        self.eq.keeper_code_id = False
        self.eq.keeper_code_id = self.b1
        self.assertEqual(intake.keeper_code_id, self.b1)

    def test_intake_keeper_change_clears_code(self):
        intake = self._intake()
        intake.keeper_code_id = self.a1
        self.assertEqual(intake.keeper_id, self.keeper_a)
        with Form(intake) as form:
            form.keeper_id = self.keeper_b
            self.assertFalse(form.keeper_code_id)
        self.assertEqual(self.eq.managed_by_id, self.keeper_b)
        self.assertFalse(self.eq.keeper_code_id)
        self.assertFalse(intake.keeper_code_id)
