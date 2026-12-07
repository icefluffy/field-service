# Copyright 2026 TI-Consulting
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
import base64
import binascii

from lxml import etree
from markupsafe import Markup, escape

from odoo import _, api, models
from odoo.exceptions import UserError
from odoo.tools import is_html_empty

# Photos are resized on the phone; this only guards against abuse.
MAX_PHOTO_BYTES = 15 * 1024 * 1024
MAX_PHOTOS = 20


def add_photo_widget(arch):
    """Put the Add photo button directly under the Solution field."""
    root = etree.fromstring(arch.encode() if isinstance(arch, str) else arch)
    if root.xpath("//widget[@name='fsm_mobile_photo']"):
        return arch
    fields = [
        f for f in root.xpath("//sheet//field[@name='resolution']")
        if not f.xpath("ancestor::field")
    ]
    if not fields:
        return arch
    field = fields[0]
    widget = etree.Element(
        "widget", name="fsm_mobile_photo", colspan="2",
    )
    field.addnext(widget)
    return etree.tostring(root, encoding="unicode")


class FsmOrder(models.Model):
    _inherit = "fsm.order"

    @api.model
    def get_view(self, view_id=None, view_type="form", **options):
        result = super().get_view(view_id=view_id, view_type=view_type, **options)
        # fsm_mobile_scroll is set by the web client on phones and tablets
        # only (fieldservice_locomotive_mobile), so the PC view is unchanged.
        if view_type == "form" and self.env.context.get("fsm_mobile_scroll"):
            result = dict(result)
            result["arch"] = add_photo_widget(result["arch"])
        return result

    def mobile_add_photos(self, photos):
        """Save phone photos on the order and show them in the Solution.

        ``photos``: list of dicts with ``name``, ``mimetype`` and ``data``
        (base64). Each photo becomes an attachment of this order and an
        image at the end of the Solution text, so the order report prints it.
        """
        self.ensure_one()
        self.check_access("write")
        if not photos:
            return False
        if len(photos) > MAX_PHOTOS:
            raise UserError(_("Add at most %s photos at once.", MAX_PHOTOS))
        Attachment = self.env["ir.attachment"]
        images = []
        for photo in photos:
            mimetype = (photo.get("mimetype") or "").lower()
            if mimetype not in ("image/jpeg", "image/png", "image/webp"):
                raise UserError(_("Only photos (JPEG, PNG or WEBP) can be added."))
            data = photo.get("data") or ""
            try:
                raw = base64.b64decode(data, validate=True)
            except (binascii.Error, ValueError) as err:
                raise UserError(_("The photo could not be read.")) from err
            if not raw or len(raw) > MAX_PHOTO_BYTES:
                raise UserError(_("The photo is empty or too large."))
            name = (photo.get("name") or "photo.jpg")[:128]
            attachment = Attachment.create({
                "name": name,
                "datas": data,
                "mimetype": mimetype,
                "res_model": self._name,
                "res_id": self.id,
            })
            token = attachment.generate_access_token()[0]
            images.append(Markup(
                '<p><img src="/web/image/%s?access_token=%s" class="img-fluid" '
                'data-attachment-id="%s" alt="%s" style="max-width: 100%%;"></p>'
            ) % (attachment.id, token, attachment.id, escape(name)))
        current = self.resolution
        html = Markup("") if not current or is_html_empty(current) else Markup(current)
        self.write({"resolution": html + Markup("").join(images)})
        return True
