# Copyright 2026 TI-Consulting
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
"""Leaf spring and coil spring become one choice: spring_type.

Fill it from the old tick boxes before they turn into computed fields.
Records with both or neither ticked stay empty: the technician picks one
before completing (open records) or a correction sets it (completed ones).
"""
import logging

_logger = logging.getLogger(__name__)


def migrate(cr, version):
    cr.execute(
        "ALTER TABLE fsm_wheelset_report ADD COLUMN IF NOT EXISTS spring_type varchar"
    )
    cr.execute(
        """
        UPDATE fsm_wheelset_report
           SET spring_type = CASE WHEN leaf_spring THEN 'leaf' ELSE 'coil' END
         WHERE spring_type IS NULL
           AND COALESCE(leaf_spring, false) <> COALESCE(coil_spring, false)
        """
    )
    _logger.info("spring_type set on %s wheelset record(s)", cr.rowcount)
    cr.execute(
        """
        SELECT name FROM fsm_wheelset_report
         WHERE spring_type IS NULL AND leaf_spring AND coil_spring
        """
    )
    both = [r[0] for r in cr.fetchall()]
    if both:
        _logger.warning(
            "Both springs ticked, spring type left empty: %s", ", ".join(both)
        )
