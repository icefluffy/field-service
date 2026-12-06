# Copyright 2026 TI-Consulting
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
from unittest.mock import patch

from odoo import fields
from odoo.tests import TransactionCase, new_test_user, tagged


@tagged("post_install", "-at_install")
class TestStockRequestNotify(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.env = cls.env(context=dict(cls.env.context, tracking_disable=True))
        cls.channel = cls.env.ref(
            "fieldservice_stock_request_notify.channel_warehouse"
        )
        cls.activity_type = cls.env.ref(
            "fieldservice_stock_request_notify.activity_type_prepare_material"
        )
        groups_wh = "base.group_user,stock.group_stock_user,"
        groups_wh += "stock_request.group_stock_request_manager,"
        groups_wh += "fieldservice.group_fsm_user_own"
        cls.mag1 = new_test_user(
            cls.env, "mag1", groups_wh, email="mag1@example.com",
            notification_type="inbox",
        )
        cls.mag2 = new_test_user(
            cls.env, "mag2", groups_wh, email="mag2@example.com",
            notification_type="email",
        )
        cls.coord_dossier = new_test_user(
            cls.env, "coord_d", "base.group_user,fieldservice.group_fsm_user",
            email="cd@example.com", notification_type="inbox",
        )
        cls.coord_client = new_test_user(
            cls.env, "coord_c", "base.group_user,fieldservice.group_fsm_user",
            email="cc@example.com", notification_type="inbox",
        )
        cls.tech = new_test_user(
            cls.env, "tech_n",
            "base.group_user,stock.group_stock_user,uom.group_uom,"
            "stock_request.group_stock_request_user,fieldservice.group_fsm_user",
            email="tech@example.com",
        )
        cls.warehouse = cls.env["stock.warehouse"].search(
            [("company_id", "=", cls.env.company.id)], limit=1
        )
        cls.warehouse.fsm_notify_user_ids = cls.mag1 | cls.mag2
        cls.product = cls.env["product.product"].create(
            {"name": "Remblok", "is_storable": True, "standard_price": 12.5}
        )
        cls.env["stock.quant"]._update_available_quantity(
            cls.product, cls.warehouse.lot_stock_id, 10
        )
        cls.customer = cls.env["res.partner"].create({"name": "Klant N"})
        cls.location = cls.env["fsm.location"].create(
            {
                "name": "Werkplaats N",
                "owner_id": cls.customer.id,
                "customer_id": cls.customer.id,
                "inventory_location_id": cls.env.ref(
                    "stock.stock_location_customers"
                ).id,
            }
        )
        cls.equipment = cls.env["fsm.equipment"].create(
            {"name": "WAGON-N-1", "location_id": cls.location.id}
        )
        cls.client_order = cls.env["fsm.client.order"].create(
            {
                "reference": "REF-N",
                "customer_id": cls.customer.id,
                "user_id": cls.coord_client.id,
            }
        )
        cls.dossier = cls.env["fsm.dossier"].create(
            {
                "equipment_id": cls.equipment.id,
                "location_id": cls.location.id,
                "customer_id": cls.customer.id,
                "client_order_id": cls.client_order.id,
                "user_id": cls.coord_dossier.id,
            }
        )
        cls.order = cls.env["fsm.order"].create(
            {"location_id": cls.location.id, "dossier_id": cls.dossier.id}
        )

    def _request(self, qty=2, user=None):
        return (
            self.env["stock.request"]
            .with_user(user or self.tech)
            .create(
                {
                    "fsm_order_id": self.order.id,
                    "product_id": self.product.id,
                    "product_uom_qty": qty,
                    "product_uom_id": self.product.uom_id.id,
                    "direction": "outbound",
                    "picking_policy": "direct",
                    "location_id": self.location.inventory_location_id.id,
                    "expected_date": fields.Datetime.now(),
                }
            )
        )

    def test_01_staff_joined_channel(self):
        members = self.channel.channel_member_ids.partner_id
        self.assertIn(self.mag1.partner_id, members)
        self.assertIn(self.mag2.partner_id, members)
        self.assertNotIn(self.coord_dossier.partner_id, members)

    def test_02_new_request_notifies(self):
        before = len(self.channel.message_ids)
        # keep the e-mails in the queue (tests send and delete them at once)
        with patch.object(type(self.env["mail.mail"]), "send_after_commit"):
            request = self._request()
        order = request.order_id
        # one short channel message per product line
        self.assertEqual(len(self.channel.message_ids), before + 1)
        msg = self.channel.message_ids[0]
        self.assertIn("Remblok", msg.body)
        self.assertIn(self.order.name, msg.body)
        self.assertEqual(msg.author_id, self.tech.partner_id)
        # one to-do per warehouse user on the request order
        acts = order.activity_ids.filtered(
            lambda a: a.activity_type_id == self.activity_type
        )
        self.assertEqual(acts.user_id, self.mag1 | self.mag2)
        # notification for staff and both coordinators
        note = order.message_ids.filtered(
            lambda m: m.subtype_id == self.env.ref("mail.mt_note")
            and m.partner_ids
        )[:1]
        expected = (
            self.mag1 | self.mag2 | self.coord_dossier | self.coord_client
        ).partner_id
        self.assertEqual(note.partner_ids, expected)
        notif = {n.res_partner_id: n.notification_type for n in note.notification_ids}
        self.assertEqual(notif[self.mag1.partner_id], "inbox")
        self.assertEqual(notif[self.mag2.partner_id], "email")
        self.assertEqual(notif[self.coord_dossier.partner_id], "inbox")
        # inbox users also get an e-mail
        mails = self.env["mail.mail"].search(
            [("model", "=", order._name), ("res_id", "=", order.id)]
        )
        mailed = mails.recipient_ids
        for user in (self.mag1, self.coord_dossier, self.coord_client):
            self.assertIn(user.partner_id, mailed)
        # the technician (follower) is not notified of the note
        self.assertNotIn(self.tech.partner_id, note.notification_ids.res_partner_id)

    def test_03_second_line_no_extra_todo(self):
        r1 = self._request(1)
        before = len(self.channel.message_ids)
        r2 = self._request(3)
        self.assertEqual(r1.order_id, r2.order_id)
        self.assertEqual(len(self.channel.message_ids), before + 1)
        acts = r1.order_id.activity_ids.filtered(
            lambda a: a.activity_type_id == self.activity_type
        )
        self.assertEqual(len(acts), 2)

    def test_04_delivery_closes_todos_and_notes_work_order(self):
        request = self._request(2)
        order = request.order_id
        order.with_user(self.mag1).action_submit()
        order.with_user(self.mag1).action_confirm()
        picking = order.picking_ids
        self.assertTrue(picking)
        picking.action_assign()
        for move in picking.move_ids:
            move.quantity = move.product_uom_qty
            move.picked = True
        picking.with_user(self.mag1).button_validate()
        self.assertEqual(picking.state, "done")
        self.assertEqual(request.state, "done")
        acts = order.activity_ids.filtered(
            lambda a: a.activity_type_id == self.activity_type
        )
        self.assertFalse(acts)
        bodies = " ".join(self.order.message_ids.mapped("body"))
        self.assertIn(picking.name, bodies)

    def test_05_cancel_closes_todos(self):
        request = self._request(1)
        order = request.order_id
        order.action_cancel()
        self.assertFalse(
            order.activity_ids.filtered(
                lambda a: a.activity_type_id == self.activity_type
            )
        )

    def test_06_no_dossier_only_staff(self):
        self.order.dossier_id = False
        request = self._request(1)
        note = request.order_id.message_ids.filtered("partner_ids")[:1]
        self.assertEqual(note.partner_ids, (self.mag1 | self.mag2).partner_id)

    def test_07_line_without_unit_gets_product_unit(self):
        """Phone lines of users without the Units of Measure group come
        without a unit (fieldservice_stock_request fills it in)."""
        request = (
            self.env["stock.request"]
            .with_user(self.tech)
            .create(
                {
                    "fsm_order_id": self.order.id,
                    "product_id": self.product.id,
                    "product_uom_qty": 1,
                    "direction": "outbound",
                    "picking_policy": "direct",
                    "location_id": self.location.inventory_location_id.id,
                }
            )
        )
        self.assertEqual(request.product_uom_id, self.product.uom_id)
