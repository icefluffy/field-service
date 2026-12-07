# Copyright 2026 TI-Consulting
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
import base64

from lxml import etree

from odoo.exceptions import UserError
from odoo.tests import TransactionCase, tagged

# 1x1 white PNG
PNG = (
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAIAAACQd1PeAAAADElEQVR4nGP4"
    "//8/AAX+Av4N70a4AAAAAElFTkSuQmCC"
)


@tagged("post_install", "-at_install")
class TestMobilePhoto(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        partner = cls.env.user.partner_id
        location = cls.env["fsm.location"].create({
            "name": "Photo test depot",
            "owner_id": partner.id,
            "customer_id": partner.id,
        })
        cls.order = cls.env["fsm.order"].create({"location_id": location.id})

    def _arch(self, **ctx):
        view = self.env["fsm.order"].with_context(**ctx).get_view(view_type="form")
        return etree.fromstring(view["arch"])

    def test_button_only_on_phones(self):
        self.assertFalse(self._arch().xpath("//widget[@name='fsm_mobile_photo']"))
        root = self._arch(fsm_mobile_scroll=True)
        widgets = root.xpath("//widget[@name='fsm_mobile_photo']")
        self.assertEqual(len(widgets), 1)
        self.assertEqual(widgets[0].getprevious().get("name"), "resolution")

    def test_photo_in_solution_and_report(self):
        self.order.resolution = "<p>Brake block replaced</p>"
        self.order.mobile_add_photos(
            [{"name": "brake.png", "mimetype": "image/png", "data": PNG}]
        )
        attachment = self.env["ir.attachment"].search([
            ("res_model", "=", "fsm.order"), ("res_id", "=", self.order.id),
        ])
        self.assertEqual(len(attachment), 1)
        self.assertIn("/web/image/%s?access_token=" % attachment.id, self.order.resolution)
        self.assertIn("Brake block replaced", self.order.resolution)
        images = self.order._get_report_images()
        self.assertEqual(len(images), 1)
        self.assertTrue(images[0].startswith("data:image/png;base64,"))
        self.assertEqual(base64.b64decode(images[0].split(",")[1]), base64.b64decode(PNG))

    def test_rejects_non_image(self):
        with self.assertRaises(UserError):
            self.order.mobile_add_photos(
                [{"name": "x.pdf", "mimetype": "application/pdf", "data": PNG}]
            )
