# Copyright 2026 TI-Consulting
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
from datetime import timedelta

from lxml import etree

from odoo import fields
from odoo.tests import Form, TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestMobileView(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.team = cls.env["fsm.team"].create({"name": "Mobile test team"})
        cls.team.mobile_scroll_orders = True
        partner = cls.env.user.partner_id
        worker = cls.env["fsm.person"].search(
            [("partner_id", "=", partner.id)], limit=1
        ) or cls.env["fsm.person"].create(
            {"name": partner.name, "partner_id": partner.id}
        )
        if "membership_team_ids" in worker._fields:
            worker.membership_team_ids = [(4, cls.team.id)]
        cls.has_membership = "membership_team_ids" in worker._fields
        cls.location = cls.env["fsm.location"].create(
            {
                "name": "Mobile test depot",
                "owner_id": partner.id,
                "customer_id": partner.id,
            }
        )

    def _arch(self):
        view = self.env["fsm.order"].with_context(fsm_mobile_scroll=True).get_view(
            view_type="form"
        )
        return etree.fromstring(view["arch"])

    def test_start_between_assigned_and_description(self):
        if not self.has_membership:
            self.skipTest("fieldservice_worker_teams not installed")
        root = self._arch()
        start = root.xpath("//button[@name='action_mobile_record_start']")
        self.assertEqual(len(start), 1)
        box = start[0].getparent()
        self.assertEqual(box.getnext().get("name"), "description_grp")
        self.assertTrue(box.getprevious().xpath(".//field[@name='person_id']"))
        self.assertFalse(box.xpath("ancestor::div[contains(@class, 'o_fsm_mobile_scroll')]"))
        stop = root.xpath("//button[@name='action_mobile_record_stop']")
        self.assertEqual(len(stop), 1)

    def test_inventory_section(self):
        if not self.has_membership or "stock_request_ids" not in self.env["fsm.order"]._fields:
            self.skipTest("fieldservice_stock_request not installed")
        root = self._arch()
        section = root.xpath("//div[contains(@class, 'o_fsm_mobile_scroll')]/div[@id='stock']")
        self.assertTrue(section)
        self.assertFalse(section[0].get("invisible"))
        lines = section[0].xpath(".//field[@name='stock_request_ids']")[0]
        shown = [
            f.get("name") for f in lines.xpath("./list/field")
            if not f.get("column_invisible")
        ]
        self.assertEqual(shown, ["product_id", "product_uom_qty"])
        self.assertIn("outbound", lines.get("context"))
        # Stop comes after the material lines.
        self.assertTrue(section[0].xpath(".//button[@name='action_mobile_record_stop']"))

    def test_add_material_line(self):
        if not self.has_membership or "stock_request_ids" not in self.env["fsm.order"]._fields:
            self.skipTest("fieldservice_stock_request not installed")
        product = self.env["product.product"].create(
            {"name": "Mobile test bolt", "is_storable": True}
        )
        order = self.env["fsm.order"].create(
            {"location_id": self.location.id, "team_id": self.team.id}
        )
        if not order.warehouse_id:
            order.warehouse_id = self.env["stock.warehouse"].search(
                [("company_id", "=", self.env.company.id)], limit=1
            )
        before = fields.Datetime.now() - timedelta(seconds=5)
        with Form(order.with_context(fsm_mobile_scroll=True)) as form:
            with form.stock_request_ids.new() as line:
                line.product_id = product
                line.product_uom_qty = 3
        request = order.stock_request_ids
        self.assertEqual(len(request), 1)
        self.assertEqual(request.direction, "outbound")
        self.assertEqual(request.product_uom_qty, 3)
        self.assertEqual(request.product_uom_id, product.uom_id)
        self.assertGreaterEqual(request.expected_date, before)
