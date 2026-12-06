# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo.exceptions import AccessError
from odoo.tests import new_test_user, tagged
from odoo.tests.common import TransactionCase


@tagged("post_install", "-at_install")
class TestFSMUserAccess(TransactionCase):
    """A field service user must work on every wagon of his company, not
    only on the maintenance equipment he follows."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.partner = cls.env["res.partner"].create({"name": "Partner"})
        cls.location = (
            cls.env["fsm.location"]
            .with_context(default_customer_id=cls.partner.id)
            .create({"name": "Access Location", "owner_id": cls.partner.id})
        )
        cls.technician = new_test_user(
            cls.env,
            login="fsm_tech_access",
            groups="base.group_user,fieldservice.group_fsm_user",
        )
        cls.equipment = cls.env["fsm.equipment"].create(
            {"name": "Wagon 1", "current_location_id": cls.location.id}
        )

    def test_not_a_follower(self):
        self.assertNotIn(
            self.technician.partner_id,
            self.equipment.maintenance_equipment_id.message_partner_ids,
        )
        self.assertFalse(
            self.technician.has_group("maintenance.group_equipment_manager")
        )

    def test_read_write_create(self):
        equipment = self.equipment.with_user(self.technician)
        equipment.check_access("read")
        self.assertEqual(equipment.name, "Wagon 1")
        # name lives on the delegated maintenance.equipment
        equipment.write({"name": "Wagon 1b"})
        self.assertEqual(self.equipment.name, "Wagon 1b")
        new = (
            self.env["fsm.equipment"]
            .with_user(self.technician)
            .create({"name": "Wagon 2", "current_location_id": self.location.id})
        )
        self.assertTrue(new.maintenance_equipment_id)

    def test_no_unlink(self):
        with self.assertRaises(AccessError):
            self.equipment.maintenance_equipment_id.with_user(
                self.technician
            ).unlink()

    def test_request_of_order_readable(self):
        order = self.env["fsm.order"].create(
            {
                "location_id": self.location.id,
                "type": self.env.ref(
                    "fieldservice_maintenance.fsm_order_type_maintenance"
                ).id,
                "equipment_ids": [(6, 0, [self.equipment.id])],
            }
        )
        self.assertTrue(order.request_id)
        request = order.request_id.with_user(self.technician)
        request.check_access("read")
        request.check_access("write")
