# Copyright 2026 TI-Consulting
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
import logging

from odoo import SUPERUSER_ID, api

_logger = logging.getLogger(__name__)


def migrate(cr, version):
    """Add 'Brake inscription' to wagon products."""
    env = api.Environment(cr, SUPERUSER_ID, {"active_test": False})
    wagons = env["product.product"].search([]).filtered(
        lambda p: p._is_wagon_product()
    )
    wagons._ensure_wagon_property_definitions()
    _logger.info("Brake inscription property checked on %s product(s).", len(wagons))
