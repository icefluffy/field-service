# Copyright 2026 TI-Consulting
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
from odoo import SUPERUSER_ID, api

from odoo.addons.fieldservice_equipment_stock.models.wagon_properties import (
    align_open_forms,
)


def migrate(cr, version):
    """The brake inscription is now shared with the wagon.

    Values that are only on an open report are copied to the wagon; after
    that the wagon wins. Completed reports keep their value.
    """
    env = api.Environment(cr, SUPERUSER_ID, {})
    reports = env["fsm.wagon.intake"].search([("state", "in", ("draft", "progress"))])
    align_open_forms(
        reports, {"brake_inscription": "brake_inscription"},
        lambda r: r.equipment_id.lot_id,
    )
