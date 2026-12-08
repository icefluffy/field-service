# Copyright 2026 TI-Consulting
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
import base64
import json
import re
from urllib.parse import parse_qs, urlencode, urlparse

from lxml import html as lxml_html
from markupsafe import Markup

from odoo import _, api, fields, models
from odoo.exceptions import AccessError
from odoo.tools import html2plaintext, is_html_empty

from .report_docx import CONTENT_W_EMU, PHOTO_MAX_H_EMU, DocxBuilder


class FSMOrder(models.Model):
    _inherit = "fsm.order"

    uic_code_print = fields.Char(
        compute="_compute_equipment_property_values",
    )
    tare_print = fields.Char(
        compute="_compute_equipment_property_values",
    )
    revision_frame_print = fields.Char(
        compute="_compute_equipment_property_values",
    )

    @api.depends(
        "equipment_id",
        "equipment_ids",
        "equipment_id.lot_properties",
        "equipment_ids.lot_properties",
    )
    def _compute_equipment_property_values(self):
        for order in self:
            equipment = order.equipment_id or order.equipment_ids[:1]
            properties = (equipment.lot_properties or {}) if equipment else {}
            definition = (
                (equipment.product_id.lot_properties_definition or [])
                if equipment and equipment.product_id
                else []
            )

            labels_by_name = {
                prop["name"]: (prop.get("string") or "").strip().casefold()
                for prop in definition
                if isinstance(prop, dict) and prop.get("name")
            }

            values = {
                labels_by_name.get(key): value
                for key, value in properties.items()
            }

            order.uic_code_print = str(values.get("uic code") or "")
            order.tare_print = str(values.get("tare") or "")
            order.revision_frame_print = str(values.get("revision frame") or "")
    
    def _get_workorder_customer(self):
        self.ensure_one()

        if self.bill_to == "contact" and self.customer_id:
            return self.customer_id

        return self.location_id.customer_id

    def _get_workorder_location_directions(self):
        self.ensure_one()
        return html2plaintext(self.location_directions or "").strip()

    def action_print_workorder(self):
        self.ensure_one()
        return self.env.ref(
            "fieldservice_print_workorder.action_report_workorder"
        ).report_action(self)

    def action_preview_workorder(self):
        self.ensure_one()

        query = urlencode({
            "context": json.dumps({
                "lang": self.env.user.lang or "en_US",
            }),
            "force_context_lang": "1",
        })

        return {
            "type": "ir.actions.act_url",
            "url": (
                "/report/html/"
                "fieldservice_print_workorder.report_workorder_document/"
                f"{self.id}?{query}"
            ),
            "target": "new",
        }

    # ------------------------------------------------------------------
    # Customer report ("Rapport") available once the order is completed
    # ------------------------------------------------------------------

    report_comment = fields.Text(
        string="Report Comment",
        help="Comment printed in the Comment section of the customer report.",
    )
    show_report_button = fields.Boolean(
        compute="_compute_show_report_button",
    )

    @api.depends("stage_id", "stage_id.sequence")
    def _compute_show_report_button(self):
        completed = self.env.ref("fieldservice.fsm_stage_completed", False)
        cancelled = self.env.ref("fieldservice.fsm_stage_cancelled", False)
        for order in self:
            stage = order.stage_id
            if not stage or not completed or stage == cancelled:
                order.show_report_button = False
                continue
            # Completed itself, or any order stage shown after it in the
            # status bar (e.g. Released, Invoiced).
            order.show_report_button = stage == completed or (
                stage.stage_type == "order"
                and (stage.sequence, stage.name or "", stage.id)
                > (completed.sequence, completed.name or "", completed.id)
            )

    def action_preview_report(self):
        """Open the customer report PDF in a new browser tab."""
        self.ensure_one()
        query = urlencode({
            "context": json.dumps({"lang": self.env.user.lang or "en_US"}),
        })
        return {
            "type": "ir.actions.act_url",
            "url": (
                "/report/pdf/"
                "fieldservice_print_workorder.report_rsn_order_document/"
                f"{self.id}?{query}"
            ),
            "target": "new",
        }

    def action_download_report_docx(self):
        """Download the customer report as an editable Word document."""
        self.ensure_one()
        return {
            "type": "ir.actions.act_url",
            "url": f"/fieldservice_print_workorder/report_docx/{self.id}",
            "target": "self",
        }

    def _get_report_docx_filename(self):
        self.ensure_one()
        name = "%s - %s.docx" % (_("Report"), self.name or "")
        return re.sub(r'[\\/:*?"<>|]+', "-", name)

    @staticmethod
    def _report_html_to_text(value):
        """HTML to plain text keeping paragraphs and line breaks."""
        if not value or is_html_empty(str(value)):
            return ""
        root = lxml_html.fragment_fromstring(str(value), create_parent="div")
        blocks = {"p", "div", "li", "h1", "h2", "h3", "h4", "h5", "h6", "tr", "pre"}
        for el in root.iter():
            if not isinstance(el.tag, str):
                continue
            if el.tag == "br" or (el.tag in blocks and el is not root):
                el.tail = "\n" + (el.tail or "")
            if el.tag == "li":
                el.text = "- " + (el.text or "")
        lines = [line.strip() for line in root.text_content().split("\n")]
        text = "\n".join(lines).strip()
        return re.sub(r"\n{3,}", "\n\n", text)

    def _render_report_docx(self):
        """The customer report as .docx bytes, same content as the PDF."""
        self.ensure_one()
        company = self.company_id or self.env.company
        location = self.location_id
        loc_contact = self._get_report_location_contact()
        invoice_partner = self._get_report_invoice_partner()
        doc = DocxBuilder()

        doc.title(_("REPORT"))

        # Logo and company address
        logo = ""
        if company.logo:
            logo = doc.image_run(
                base64.b64decode(company.logo),
                int(320 * 9525), int(95 * 9525),
            )
        address = [company.name, company.street, company.street2]
        city = " ".join(filter(None, [company.zip, company.city]))
        address = [a for a in address + [city] if a]
        doc.table(
            [60, 40],
            [[[doc.para(logo)], [doc.para(doc.run(a)) for a in address]]],
        )

        # Info
        doc.heading(_("Info"))
        doc.table([24, 36, 20, 20], [
            [(_("Worker:"), True), self._get_report_workers(),
             (_("Reference:"), True), self._get_report_reference()],
            [(_("Execution date:"), True), self._get_report_execution_date(), "", ""],
            [(_("Work order number:"), True), self.name or "", "", ""],
            [(_("Object number:"), True), self._get_report_equipment_number(), "", ""],
            [(_("Own reference:"), True), self._get_report_own_reference(), "", ""],
        ])

        # Location / invoice address
        doc.table([60, 40], [[
            [doc.para(doc.run(_("Service location:"), bold=True, color="E84C1F", size=17),
                      space_before=300, space_after=120)],
            [doc.para(doc.run(_("Invoice address:"), bold=True, color="E84C1F", size=17),
                      space_before=300, space_after=120)],
        ]])
        street = "\n".join(filter(None, [location.street, location.street2]))
        inv_street = "\n".join(
            filter(None, [invoice_partner.street, invoice_partner.street2])
        )
        doc.table([20, 40, 40], [
            [(_("Name:"), True), self.location_track_display or "",
             invoice_partner.commercial_partner_id.name or invoice_partner.name or ""],
            [(_("Contact person:"), True), loc_contact.name or "", ""],
            [(_("Address:"), True), street, inv_street],
            [(_("Address code"), True), location.ref or "", ""],
            [(_("Postcode / city:"), True),
             " ".join(filter(None, [location.zip, location.city])),
             " ".join(filter(None, [invoice_partner.zip, invoice_partner.city]))],
        ])

        # Work to be performed
        doc.heading(_("Work to be performed:"))
        description = self._report_html_to_text(self.description)
        if description:
            doc.text(description)

        # Work performed
        doc.heading(_("Work performed:"))
        resolution = self._report_html_to_text(self._get_report_resolution_html())
        if resolution:
            doc.text(resolution)
            doc.add(doc.para(space_after=60))
        activities = self._get_report_activities()
        if activities:
            doc.table(
                [38, 47, 15],
                [[a["code"], a["name"], self._format_report_qty(a["qty"])]
                 for a in activities],
                header=[_("Activity"), _("Description"), _("Quantity")],
            )

        # Materials used
        doc.heading(_("Materials used:"))
        materials = self._get_report_materials()
        if materials:
            doc.table(
                [23, 62, 15],
                [[m["code"], m["name"], self._format_report_qty(m["qty"])]
                 for m in materials],
                header=[_("Article number"), _("Description"), _("Quantity")],
            )

        # Comment
        doc.heading(_("Comment:"))
        work_text = self._get_report_work_performed_text()
        if work_text:
            doc.text(work_text)
        if self.report_comment:
            if work_text:
                doc.add(doc.para(space_after=60))
            doc.text(self.report_comment)
        if not work_text and not self.report_comment:
            doc.text(_("No comment specified."))

        # Photos from the Resolution field, one per page
        for src in self._get_report_images():
            run = doc.image_run(
                doc.data_uri_bytes(src), CONTENT_W_EMU, PHOTO_MAX_H_EMU
            )
            if run:
                doc.add(doc.para(run, page_break_before=True))

        return doc.render()

    # Helpers used by the report template ------------------------------

    _REPORT_ATTACHMENT_URL_RE = re.compile(
        r"/web/(?:image|content)/(?:ir\.attachment/)?(\d+)"
    )

    def _get_report_execution_date(self):
        self.ensure_one()
        value = self.date_end or self.date_start or self.scheduled_date_start
        if not value:
            return ""
        return fields.Datetime.context_timestamp(self, value).strftime("%d-%m-%Y")

    def _get_report_workers(self):
        self.ensure_one()
        workers = self.person_id
        if "person_ids" in self._fields:
            workers |= self.person_ids
        return ", ".join(workers.mapped("name"))

    def _get_report_equipment_number(self):
        """Wagon (equipment) number, grouped like on the work order."""
        self.ensure_one()
        equipment = self.equipment_id or self.equipment_ids[:1]
        if not equipment:
            return ""
        source = (equipment.lot_id.name if equipment.lot_id else equipment.name) or ""
        raw = source.replace(" ", "").replace("-", "")
        if len(raw) == 12 and raw.isdigit():
            return " ".join((raw[0:2], raw[2:4], raw[4:8], raw[8:11], raw[11:]))
        return source.strip()

    def _get_report_keeper_code(self):
        """First keeper code of the customer, else the wagon's keeper code."""
        self.ensure_one()
        customer = self.customer_id if "customer_id" in self._fields else False
        customer = customer or self.location_id.customer_id
        partner = customer.commercial_partner_id if customer else False
        if partner and "keeper_code_ids" in partner._fields and partner.keeper_code_ids:
            return partner.keeper_code_ids[:1].name or ""
        equipment = self.equipment_id or self.equipment_ids[:1]
        if equipment and "keeper_code_id" in equipment._fields:
            return equipment.keeper_code_id.name or ""
        return ""

    def _get_report_own_reference(self):
        """Keeper code - last four digits of the object number - order number.

        E.g. 'RTX-0314-FO129'. A missing part is printed as XXX.
        """
        self.ensure_one()
        digits = re.sub(r"\D", "", self._get_report_equipment_number())
        parts = [
            self._get_report_keeper_code(),
            digits[-4:] if len(digits) >= 4 else "",
            self.name or "",
        ]
        return "-".join(p or "XXX" for p in parts)

    def _get_report_work_type(self):
        self.ensure_one()
        return self.type.name or self.template_id.name or ""

    def _get_report_reference(self):
        self.ensure_one()
        for fname in ("customer_reference", "x_customer_order_ref"):
            if fname in self._fields and self[fname]:
                return self[fname]
        if "sale_id" in self._fields and self.sale_id.client_order_ref:
            return self.sale_id.client_order_ref
        return ""

    def _get_report_location_contact(self):
        self.ensure_one()
        return self.contact_id or self.location_id.contact_id

    def _get_report_activities(self):
        """Completed order activities, printed as the work performed."""
        self.ensure_one()
        if "order_activity_ids" not in self._fields:
            return []
        activities = self.order_activity_ids.filtered(
            lambda a: a.state == "done"
        ).sorted(lambda a: (a.sequence, a.id))
        return [
            {
                # The activity name typed in the Activities tab goes in the
                # first column; the billable service in the description.
                "code": a.name or a.product_id.default_code or "",
                "name": a.product_id.name or "",
                "qty": a.quantity,
            }
            for a in activities
        ]

    def _get_report_work_performed_text(self):
        """Work performed repeated in the Comment section: the Resolution
        text, then one line per completed activity."""
        self.ensure_one()
        lines = []
        resolution = self._report_html_to_text(self._get_report_resolution_html())
        if resolution:
            lines.append(resolution)
        for act in self._get_report_activities():
            label = " - ".join(p for p in (act["code"], act["name"]) if p)
            lines.append("- %s: %s" % (label, self._format_report_qty(act["qty"])))
        return "\n".join(lines)

    def _get_report_materials(self):
        """Products used from the Inventory tab.

        Uses the stock requests of the order when there are any (outbound
        lines, not cancelled; done quantity, else requested quantity).
        Otherwise falls back to the outgoing stock moves of the order.
        Lines are grouped per product.
        """
        self.ensure_one()
        lines = []  # (product, qty)
        requests = None
        if "stock_request_ids" in self._fields:
            requests = self.stock_request_ids.filtered(
                lambda r: r.state != "cancel"
                and r.product_id
                and getattr(r, "direction", "outbound") != "inbound"
            )
        if requests:
            for req in requests:
                qty = req.qty_done or req.product_uom_qty
                lines.append((req.product_id, qty))
        elif "move_ids" in self._fields:
            moves = self.move_ids.filtered(
                lambda m: m.state != "cancel"
                and m.product_id
                and m.picking_id.picking_type_id.code == "outgoing"
            )
            for move in moves:
                qty = move.quantity if move.state == "done" else move.product_uom_qty
                lines.append((move.product_id, qty))
        grouped = {}
        for product, qty in lines:
            grouped.setdefault(product, 0.0)
            grouped[product] += qty or 0.0
        return [
            {
                "code": product.default_code or "",
                "name": product.name or "",
                "qty": qty,
            }
            for product, qty in grouped.items()
        ]

    def _get_report_invoice_partner(self):
        """Invoice address: the order's Contact/Client, like other documents."""
        self.ensure_one()
        customer = self.customer_id if "customer_id" in self._fields else False
        if not customer:
            customer = self.location_id.customer_id
        if not customer:
            return self.env["res.partner"]
        invoice_id = customer.address_get(["invoice"]).get("invoice")
        return self.env["res.partner"].browse(invoice_id) if invoice_id else customer

    @staticmethod
    def _format_report_qty(qty):
        return ("%f" % (qty or 0.0)).rstrip("0").rstrip(".")

    def _get_report_resolution_html(self):
        """Resolution (Solution) text without its images."""
        self.ensure_one()
        if not self.resolution or is_html_empty(self.resolution):
            return ""
        root = lxml_html.fragment_fromstring(str(self.resolution), create_parent="div")
        for img in root.xpath(".//img"):
            parent = img.getparent()
            if img.tail:
                prev = img.getprevious()
                if prev is not None:
                    prev.tail = (prev.tail or "") + img.tail
                else:
                    parent.text = (parent.text or "") + img.tail
            parent.remove(img)
            # Drop wrappers (e.g. <p>) left empty once the image is gone.
            while (
                parent is not root
                and not len(parent)
                and not (parent.text or "").strip()
            ):
                grandparent = parent.getparent()
                if parent.tail:
                    prev = parent.getprevious()
                    if prev is not None:
                        prev.tail = (prev.tail or "") + parent.tail
                    else:
                        grandparent.text = (grandparent.text or "") + parent.tail
                grandparent.remove(parent)
                parent = grandparent
        content = "".join(
            [root.text or ""]
            + [lxml_html.tostring(child, encoding="unicode") for child in root]
        )
        return "" if is_html_empty(content) else Markup(content)

    def _get_report_attachment_from_src(self, src, img):
        Attachment = self.env["ir.attachment"]
        attachment_id = False
        for attr in ("data-attachment-id", "data-original-id"):
            if (img.get(attr) or "").isdigit():
                attachment_id = int(img.get(attr))
                break
        if not attachment_id:
            match = self._REPORT_ATTACHMENT_URL_RE.search(src or "")
            if match:
                attachment_id = int(match.group(1))
        if not attachment_id:
            return Attachment
        attachment = Attachment.sudo().browse(attachment_id).exists()
        if not attachment:
            return Attachment
        token = parse_qs(urlparse(src or "").query).get("access_token", [""])[0]
        allowed = (
            attachment.public
            or (attachment.res_model == self._name and attachment.res_id == self.id)
            or (token and attachment.access_token and token == attachment.access_token)
        )
        if not allowed:
            try:
                # Reading as the current user applies the normal access rules.
                attachment.with_env(self.env).read(["id"])
                allowed = True
            except AccessError:
                allowed = False
        return attachment if allowed else Attachment

    def _get_report_images(self):
        """Images inserted in the Resolution field, as data URIs.

        Images are embedded so the PDF engine never has to fetch protected
        /web/image URLs itself.
        """
        self.ensure_one()
        if not self.resolution or "<img" not in str(self.resolution):
            return []
        root = lxml_html.fragment_fromstring(str(self.resolution), create_parent="div")
        images = []
        for img in root.xpath(".//img"):
            src = (img.get("src") or "").strip()
            if src.startswith("data:image/"):
                images.append(src)
                continue
            attachment = self._get_report_attachment_from_src(src, img)
            if attachment and attachment.datas:
                mimetype = attachment.mimetype or "image/png"
                if not mimetype.startswith("image/"):
                    continue
                images.append(
                    "data:%s;base64,%s" % (mimetype, attachment.datas.decode())
                )
            elif src.startswith(("http://", "https://")):
                images.append(src)
        return images
