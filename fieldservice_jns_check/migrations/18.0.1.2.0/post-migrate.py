# Copyright 2026 TI-Consulting
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
"""Give the existing customer layouts the logo of the customer's own form.

The layouts are noupdate data, so an upgrade does not load the new logo
field from data/jns_form_data.xml. Layouts that already have a logo keep it.
"""
import base64

from odoo import SUPERUSER_ID, api
from odoo.tools.misc import file_open

LOGOS = {
    "jns_form_lineas": "lineas",
    "jns_form_iswi_fr": "vpi",
    "jns_form_iswi_de": "vpi",
    "jns_form_iswi_en": "vpi",
    "jns_form_mii": "mercitalia",
    "jns_form_hupac": "hupac",
}


def migrate(cr, version):
    env = api.Environment(cr, SUPERUSER_ID, {})
    for xmlid, name in LOGOS.items():
        form = env.ref("fieldservice_jns_check.%s" % xmlid, raise_if_not_found=False)
        if not form or form.logo:
            continue
        path = "fieldservice_jns_check/static/src/img/%s.png" % name
        with file_open(path, "rb") as image:
            form.logo = base64.b64encode(image.read())
