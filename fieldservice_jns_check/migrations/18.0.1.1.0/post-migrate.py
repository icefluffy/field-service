# Copyright 2026 TI-Consulting
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
"""18.0.1.1.0: 'Performed by' is now a technician (fsm.person).

Existing checks get the technician of their work order, or else the
technician linked to the user who entered the check.
"""
from odoo import SUPERUSER_ID, api


def migrate(cr, version):
    env = api.Environment(cr, SUPERUSER_ID, {})
    Person = env["fsm.person"].with_context(active_test=False)
    checks = env["fsm.jns.check"].with_context(active_test=False).search(
        [("performer_id", "=", False)]
    )
    for check in checks:
        person = check.order_id.person_id or Person.search(
            [("partner_id", "=", check.filled_by_id.partner_id.id)], limit=1,
        )
        if person:
            # Plain SQL: completed checks are locked against normal writes.
            cr.execute(
                "UPDATE fsm_jns_check SET performer_id = %s WHERE id = %s",
                (person.id, check.id),
            )
