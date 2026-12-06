# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, models
from odoo.exceptions import AccessError


class FSMOrder(models.Model):
    _inherit = "fsm.order"

    def _fsm_technician_is_planner(self):
        user = self.env.user
        return (
            self.env.su
            or user.has_group("fieldservice.group_fsm_dispatcher")
            or user.has_group("fieldservice.group_fsm_manager")
        )

    @api.model_create_multi
    def create(self, vals_list):
        """A technician who creates a work order is its worker, so he can
        open it (Release Draft Preparers only read their assigned orders)."""
        if not self._fsm_technician_is_planner():
            person = (
                self.env["fsm.person"]
                .sudo()
                .search([("partner_id", "=", self.env.user.partner_id.id)], limit=1)
            )
            if person:
                for vals in vals_list:
                    if not vals.get("person_id"):
                        vals["person_id"] = person.id
        return super().create(vals_list)

    def unlink(self):
        if not self._fsm_technician_is_planner():
            raise AccessError(
                _("Only dispatchers and managers can delete work orders.")
            )
        return super().unlink()
