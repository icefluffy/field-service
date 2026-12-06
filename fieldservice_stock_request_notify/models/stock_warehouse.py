# Copyright 2026 TI-Consulting
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
from odoo import api, fields, models


class StockWarehouse(models.Model):
    _inherit = "stock.warehouse"

    fsm_notify_user_ids = fields.Many2many(
        "res.users",
        "stock_warehouse_fsm_notify_user_rel",
        "warehouse_id",
        "user_id",
        string="Warehouse Staff",
        domain=[("share", "=", False)],
        help="Users who get a to-do, an e-mail and a notification for every "
        "product requested on a work order of this warehouse. They are also "
        "added to the Magazijn channel.",
    )

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        records._fsm_notify_join_channel()
        return records

    def write(self, vals):
        res = super().write(vals)
        if "fsm_notify_user_ids" in vals:
            self._fsm_notify_join_channel()
        return res

    def _fsm_notify_join_channel(self):
        channel = self.env.ref(
            "fieldservice_stock_request_notify.channel_warehouse",
            raise_if_not_found=False,
        )
        partners = self.mapped("fsm_notify_user_ids.partner_id")
        if not channel or not partners:
            return
        channel = channel.sudo()
        missing = partners - channel.channel_member_ids.partner_id
        if missing:
            channel._add_members(partners=missing, post_joined_message=False)
