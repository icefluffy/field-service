# Copyright 2026 TI-Consulting
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
"""The date of an open wheelset record is now set on completion.

Open records still carry the creation day as their date (the old default).
Clear it where it was never changed, so completing them sets the completion
day. Completed and replaced records keep their date.
"""


def migrate(cr, version):
    cr.execute(
        """
        UPDATE fsm_wheelset_report
           SET date = NULL
         WHERE state IN ('draft', 'progress')
           AND date = (create_date AT TIME ZONE 'UTC')::date
        """
    )
