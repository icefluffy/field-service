# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo.exceptions import AccessError
from odoo.tests import new_test_user, tagged
from odoo.tests.common import TransactionCase


@tagged("post_install", "-at_install")
class TestTechnician(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.group = cls.env.ref("fieldservice_technician.group_fsm_technician")
        cls.partner = cls.env["res.partner"].create({"name": "Customer"})
        cls.location = (
            cls.env["fsm.location"]
            .with_context(default_customer_id=cls.partner.id)
            .create({"name": "Tech Location", "owner_id": cls.partner.id})
        )
        cls.technician = new_test_user(
            cls.env,
            login="rsn_tech",
            groups="base.group_user,fieldservice.group_fsm_user,"
            "fieldservice_technician.group_fsm_technician",
        )
        cls.person = cls.env["fsm.person"].create(
            {"name": "Tech", "partner_id": cls.technician.partner_id.id}
        )
        cls.office = new_test_user(
            cls.env,
            login="rsn_office",
            groups="base.group_user,fieldservice.group_fsm_user",
        )
        cls.dispatcher = new_test_user(
            cls.env,
            login="rsn_dispatcher",
            groups="base.group_user,fieldservice.group_fsm_dispatcher",
        )

    def _new_order(self, user):
        return (
            self.env["fsm.order"]
            .with_user(user)
            .with_context(default_customer_id=self.partner.id)
            .create({"location_id": self.location.id})
        )

    def _visible(self, user):
        return self.env["ir.ui.menu"].with_user(user)._visible_menu_ids()

    def test_menus_hidden_for_technician_only(self):
        dossier_root = self.env.ref(
            "fieldservice_dossier.menu_fsm_dossier_root", raise_if_not_found=False
        )
        apps = self.env.ref("base.menu_management")
        self.assertIn(self.group, apps.excluded_group_ids)
        fsm_root = self.env.ref("fieldservice.root")
        visible = self._visible(self.technician)
        self.assertIn(fsm_root.id, visible)
        if dossier_root:
            self.assertIn(self.group, dossier_root.excluded_group_ids)
            self.assertNotIn(dossier_root.id, visible)
            self.assertIn(dossier_root.id, self._visible(self.office))

    def test_exclusions_idempotent(self):
        self.env["res.groups"]._fsm_technician_apply_menu_exclusions()
        apps = self.env.ref("base.menu_management")
        self.assertEqual(len(apps.excluded_group_ids & self.group), 1)

    def test_technician_creates_own_order(self):
        order = self._new_order(self.technician)
        self.assertEqual(order.person_id, self.person)
        order.with_user(self.technician).check_access("read")
        order.with_user(self.technician).write({"description": "Done"})

    def test_dispatcher_order_not_assigned(self):
        order = self._new_order(self.dispatcher)
        self.assertFalse(order.person_id)

    def test_delete_only_dispatcher(self):
        order = self._new_order(self.technician)
        with self.assertRaises(AccessError):
            order.with_user(self.technician).unlink()
        with self.assertRaises(AccessError):
            order.with_user(self.office).unlink()
        order.with_user(self.dispatcher).unlink()
        self.assertFalse(order.exists())

    def test_no_company_switch_loop(self):
        """A Release Draft Preparer opening an order he is not assigned to
        gets a plain access error, without a suggested company (the form
        view would switch company and reload forever)."""
        preparer_group = self.env.ref(
            "fieldservice_release.group_release_draft_preparer",
            raise_if_not_found=False,
        )
        if not preparer_group:
            self.skipTest("fieldservice_release not installed")
        self.technician.groups_id = [(4, preparer_group.id)]
        other = self._new_order(self.dispatcher)
        order = other.with_user(self.technician)
        self.assertFalse(order.has_access("read"))
        error = self.env["ir.rule"].with_user(self.technician)._make_access_error(
            "read", order
        )
        self.assertFalse(getattr(error, "context", {}).get("suggested_company"))
        own = self._new_order(self.technician)
        own.with_user(self.technician).check_access("read")
