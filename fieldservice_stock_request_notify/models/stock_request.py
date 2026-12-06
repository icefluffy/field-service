# Copyright 2026 TI-Consulting
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
from markupsafe import Markup, escape

from odoo import _, api, models

ACTIVITY_TYPE = "fieldservice_stock_request_notify.activity_type_prepare_material"
CHANNEL = "fieldservice_stock_request_notify.channel_warehouse"


class StockRequest(models.Model):
    _inherit = "stock.request"

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        if not self.env.context.get("fsm_stock_request_no_notify"):
            for request in records.filtered("fsm_order_id"):
                request._fsm_notify_new_request()
        return records

    def write(self, vals):
        res = super().write(vals)
        if "state" in vals:
            self.mapped("order_id")._fsm_notify_close_activities()
        return res

    def unlink(self):
        orders = self.mapped("order_id")
        res = super().unlink()
        orders.exists()._fsm_notify_close_activities()
        return res

    # Recipients -----------------------------------------------------------

    def _fsm_notify_warehouse_users(self):
        self.ensure_one()
        warehouse = self.warehouse_id or self.order_id.warehouse_id
        return warehouse.sudo().fsm_notify_user_ids.filtered("active")

    def _fsm_notify_coordinators(self):
        """Coordinator of the work order's dossier and of its client order."""
        self.ensure_one()
        dossier = self.fsm_order_id.sudo().dossier_id
        users = dossier.user_id | dossier.client_order_id.user_id
        return users.filtered("active")

    # Message --------------------------------------------------------------

    def _fsm_notify_title(self):
        if self.direction == "inbound":
            return _("Material return announced")
        return _("Material requested")

    def _fsm_notify_body(self):
        """Short HTML text: product, quantity, work order, dossier, client
        order, requester and the request itself (as links)."""
        self.ensure_one()
        fsm_order = self.fsm_order_id.sudo()
        dossier = fsm_order.dossier_id
        parts = [
            Markup("%s %s") % (_("Work order"), fsm_order._get_html_link()),
        ]
        if fsm_order.location_id:
            parts.append(escape(fsm_order.location_id.display_name))
        if dossier:
            parts.append(Markup("%s %s") % (_("Dossier"), dossier._get_html_link()))
        if dossier.client_order_id:
            parts.append(
                Markup("%s %s")
                % (_("Client order"), dossier.client_order_id._get_html_link())
            )
        record = self.order_id or self
        return Markup(
            "<p><b>%(title)s</b>: %(qty)s × %(product)s</p>"
            "<p>%(where)s</p><p>%(by)s %(user)s · %(req)s</p>"
        ) % {
            "title": self._fsm_notify_title(),
            "qty": "%g %s" % (self.product_uom_qty, self.product_uom_id.name),
            "product": self.product_id.display_name,
            "where": Markup(" · ").join(parts),
            "by": _("Requested by"),
            "user": self.requested_by.name or self.env.user.name,
            "req": record._get_html_link(),
        }

    def _fsm_notify_new_request(self):
        """Channel message, to-do for the warehouse staff and a direct
        notification plus e-mail for warehouse staff and coordinators."""
        self.ensure_one()
        body = self._fsm_notify_body()
        author = self.env.user.partner_id
        channel = self.env.ref(CHANNEL, raise_if_not_found=False)
        if channel:
            channel.sudo().message_post(
                body=body,
                author_id=author.id,
                message_type="comment",
                subtype_xmlid="mail.mt_comment",
            )
        staff = self._fsm_notify_warehouse_users()
        record = (self.order_id or self).sudo()
        if staff and self.order_id:
            self.order_id.sudo()._fsm_notify_schedule_activities(staff, self)
        recipients = (staff | self._fsm_notify_coordinators()) - self.env.user
        if recipients:
            self._fsm_notify_recipients(record, recipients, body, author)

    def _fsm_notify_recipients(self, record, users, body, author):
        """Odoo notification (inbox or e-mail, per user preference) and an
        e-mail for the users whose preference is "Handle in Odoo", so every
        recipient gets both an e-mail and, when he uses Odoo notifications,
        a notification."""
        self.ensure_one()
        subject = "%s: %s" % (
            self._fsm_notify_title(),
            self.fsm_order_id.name or self.display_name,
        )
        record.message_post(
            body=body,
            subject=subject,
            author_id=author.id,
            partner_ids=users.partner_id.ids,
            message_type="comment",
            subtype_xmlid="mail.mt_note",
        )
        inbox_users = users.filtered(
            lambda u: u.notification_type == "inbox" and u.partner_id.email
        )
        if not inbox_users:
            return
        link = record._notify_get_action_link("view")
        html = body + Markup('<p><a href="%s">%s</a></p>') % (
            link,
            _("Open in Odoo"),
        )
        mails = self.env["mail.mail"].sudo().create(
            {
                "subject": subject,
                "body_html": html,
                "email_from": author.email_formatted
                or self.env.company.partner_id.email_formatted,
                "recipient_ids": [(6, 0, inbox_users.partner_id.ids)],
                "model": record._name,
                "res_id": record.id,
                "auto_delete": True,
            }
        )
        mails.send_after_commit()


class StockRequestOrder(models.Model):
    _inherit = "stock.request.order"

    def _fsm_notify_schedule_activities(self, users, request):
        """One open to-do per warehouse user and request order."""
        activity_type = self.env.ref(ACTIVITY_TYPE, raise_if_not_found=False)
        if not activity_type:
            return
        for order in self:
            existing = order.activity_ids.filtered(
                lambda a: a.activity_type_id == activity_type
            ).mapped("user_id")
            for user in users - existing:
                order.with_context(mail_activity_quick_update=True).activity_schedule(
                    act_type_xmlid=ACTIVITY_TYPE,
                    date_deadline=(order.expected_date or request.expected_date).date(),
                    summary="%s: %s"
                    % (
                        activity_type.name,
                        order.fsm_order_id.name or order.name,
                    ),
                    user_id=user.id,
                )

    def _fsm_notify_close_activities(self):
        """Close the to-dos once the order is done or cancelled."""
        activity_type = self.env.ref(ACTIVITY_TYPE, raise_if_not_found=False)
        if not activity_type:
            return
        for order in self.sudo():
            if order.state not in ("done", "cancel") and order.stock_request_ids:
                continue
            activities = order.activity_ids.filtered(
                lambda a: a.activity_type_id == activity_type
            )
            if activities:
                activities.with_context(
                    mail_activity_quick_update=True
                )._action_done()
