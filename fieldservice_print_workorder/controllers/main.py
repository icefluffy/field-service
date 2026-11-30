# Copyright 2026 TI-Consulting
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
from odoo import http
from odoo.http import content_disposition, request


class FsmReportDocxController(http.Controller):
    @http.route(
        "/fieldservice_print_workorder/report_docx/<int:order_id>",
        type="http",
        auth="user",
        methods=["GET"],
    )
    def report_docx(self, order_id, **kwargs):
        order = request.env["fsm.order"].browse(order_id).exists()
        if not order:
            raise request.not_found()
        order.check_access("read")
        data = order._render_report_docx()
        return request.make_response(
            data,
            headers=[
                (
                    "Content-Type",
                    "application/vnd.openxmlformats-officedocument."
                    "wordprocessingml.document",
                ),
                ("Content-Length", str(len(data))),
                (
                    "Content-Disposition",
                    content_disposition(order._get_report_docx_filename()),
                ),
            ],
        )
