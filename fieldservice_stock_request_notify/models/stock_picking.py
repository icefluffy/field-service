# Copyright 2026 TI-Consulting
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
from markupsafe import Markup

from odoo import _, models


class StockPicking(models.Model):
    _inherit = "stock.picking"

    def _action_done(self):
        res = super()._action_done()
        for picking in self.filtered(
            lambda p: p.state == "done" and p.fsm_order_id
        ):
            picking._fsm_notify_post_done()
        return res

    def _fsm_notify_post_done(self):
        """Note on the work order: what the warehouse delivered or took back."""
        self.ensure_one()
        lines = Markup("").join(
            Markup("<li>%s × %s</li>")
            % (
                "%g %s" % (move.quantity, move.product_uom.name),
                move.product_id.display_name,
            )
            for move in self.move_ids.filtered(lambda m: m.state == "done")
        )
        # The request direction decides the wording; the picking type only
        # when no request is linked (a receipt can also fill an outbound
        # request, e.g. when the request location is the warehouse stock).
        directions = set(self.stock_request_ids.mapped("direction"))
        if directions:
            is_return = directions == {"inbound"}
        else:
            is_return = self.picking_type_code == "incoming"
        if is_return:
            title = Markup(_("Material returned to the warehouse: %s")) % self._get_html_link()
        else:
            title = Markup(_("Material delivered: %s")) % self._get_html_link()
        self.fsm_order_id.sudo().message_post(
            body=Markup("<p>%s</p><ul>%s</ul>") % (title, lines),
            message_type="comment",
            subtype_xmlid="mail.mt_note",
        )
