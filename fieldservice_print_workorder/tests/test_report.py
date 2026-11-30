# Copyright 2026 TI-Consulting
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
import io
import zipfile

from odoo.tests import HttpCase, tagged


@tagged("post_install", "-at_install")
class TestRsnReport(HttpCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        partner = cls.env.ref("base.main_partner")
        cls.location = cls.env["fsm.location"].create(
            {"name": "Test depot", "owner_id": partner.id, "customer_id": partner.id}
        )
        cls.equipment = cls.env["fsm.equipment"].create(
            {"name": "31 84 6655 001-7", "location_id": cls.location.id}
        )
        cls.order = cls.env["fsm.order"].create(
            {"location_id": cls.location.id, "equipment_id": cls.equipment.id}
        )
        cls.service = cls.env["product.product"].create(
            {"name": "FSM Reguliere uren", "type": "service"}
        )
        cls.env["fsm.activity"].create(
            {
                "fsm_order_id": cls.order.id,
                "name": "lekbak leeg maken",
                "product_id": cls.service.id,
                "quantity": 1,
                "state": "done",
            }
        )
        cls.order.report_comment = "Er is 100 liter uit de lekbak gekomen."

    def test_equipment_number(self):
        self.assertEqual(
            self.order._get_report_equipment_number(), "31 84 6655 001 7"
        )
        self.equipment.name = "Loc 12"
        self.assertEqual(self.order._get_report_equipment_number(), "Loc 12")

    def test_activity_name_in_first_column(self):
        lines = self.order._get_report_activities()
        self.assertEqual(lines[0]["code"], "lekbak leeg maken")
        self.assertEqual(lines[0]["name"], "FSM Reguliere uren")

    def test_pdf_layout(self):
        html = self.env["ir.actions.report"]._render_qweb_html(
            "fieldservice_print_workorder.report_rsn_order_document",
            self.order.ids,
        )[0].decode()
        self.assertIn("Object number:", html)
        self.assertIn("31 84 6655 001 7", html)
        self.assertIn("lekbak leeg maken", html)
        self.assertIn(">Info<", html)
        self.assertIn(">Activity</th>", html)
        self.assertNotIn("Type of work", html)

    def _document_xml(self, data):
        with zipfile.ZipFile(io.BytesIO(data)) as zf:
            self.assertIn("word/document.xml", zf.namelist())
            return zf.read("word/document.xml").decode()

    def test_docx_content(self):
        xml = self._document_xml(self.order._render_report_docx())
        for text in (
            "REPORT", "Info", "Object number:", "31 84 6655 001 7",
            "lekbak leeg maken", "FSM Reguliere uren", "100 liter",
        ):
            self.assertIn(text, xml)
        self.assertNotIn("Type of work", xml)

    def test_docx_download(self):
        action = self.order.action_download_report_docx()
        self.assertEqual(action["type"], "ir.actions.act_url")
        self.authenticate("admin", "admin")
        response = self.url_open(action["url"])
        self.assertEqual(response.status_code, 200)
        self.assertIn("wordprocessingml", response.headers["Content-Type"])
        self.assertIn(".docx", response.headers["Content-Disposition"])
        self.assertIn("lekbak leeg maken", self._document_xml(response.content))
