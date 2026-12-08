# Copyright 2026 TI-Consulting
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
from lxml import etree

SECTIONS = (
    "wheelsets_overview",
    "instructions_page",
    "planning_page",
    "execution_page",
    "activities_page",
    "stock",  # Inventory tab (page id="stock" from fieldservice_stock)
    "release_wagon",
)

# Stock request columns shown on phones/tablets; the other columns stay
# loaded (onchanges and required values still work) but are not shown.
STOCK_REQUEST_COLUMNS = ("product_id", "product_uom_qty")

# Fields of the order header area that are not shown on phones/tablets.
HIDDEN_HEADER_FIELDS = (
    "customer_reference",
    "template_id",
    "team_id",
    "vehicle_id",
    "dossier_id",
    "tag_ids",
    "fsm_code_ids",  # damage codes
)


# Buttons not shown on phones/tablets.
HIDDEN_BUTTONS = (
    "action_preview_workorder",
    "action_print_workorder",
    "action_preview_wagon_release",
    "action_print_wagon_release",
)


def _outside_notebook_and_subviews(node):
    return not node.xpath("ancestor::notebook or ancestor::field")


def _adapt_header(root):
    sheet_fields = [
        f for f in root.xpath(".//sheet//field")
        if _outside_notebook_and_subviews(f)
    ]
    # Hide unwanted fields (they stay loaded, only not displayed).
    for field in sheet_fields:
        if field.get("name") in HIDDEN_HEADER_FIELDS:
            field.set("invisible", "True")
            field.attrib.pop("required", None)
    for button in root.xpath(".//button"):
        if button.get("name") in HIDDEN_BUTTONS and not button.xpath("ancestor::field"):
            button.set("invisible", "True")
    # Put the Navigate button directly under Track.
    tracks = [
        f for f in sheet_fields
        if f.get("name") == "track" and f.get("invisible") not in ("1", "True")
    ]
    buttons = [
        b for b in root.xpath(".//sheet//button[@name='action_open_google_maps']")
        if _outside_notebook_and_subviews(b)
    ]
    if tracks and buttons:
        anchor = tracks[0]
        for button in buttons:
            button.getparent().remove(button)
            anchor.addnext(button)
            anchor = button


def _stop_button(parent, label="Stop"):
    return etree.SubElement(
        parent, "button", name="action_mobile_record_stop",
        string=label, type="object", attrib={"class": "btn-danger"},
        invisible="not date_start or date_end",
    )


def _pause_box(parent, labels):
    """Orange Pause (and Resume while paused), placed just above Stop."""
    box = etree.SubElement(
        parent, "div",
        attrib={"class": "o_fsm_mobile_time_buttons o_fsm_mobile_pause"},
    )
    etree.SubElement(
        box, "button", name="action_mobile_pause",
        string=labels["pause"], type="object", attrib={"class": "btn-warning"},
        invisible="not date_start or date_end or mobile_pause_start",
    )
    etree.SubElement(
        box, "button", name="action_mobile_resume",
        string=labels["resume"], type="object", attrib={"class": "btn-success"},
        invisible="not mobile_pause_start or date_end",
    )
    return box


def _stop_box(parent, labels):
    _pause_box(parent, labels)
    box = etree.SubElement(parent, "div", attrib={"class": "o_fsm_mobile_time_buttons"})
    _stop_button(box, labels["stop"])
    return box


def _page_key(page):
    return page.get("name") or page.get("id") or ""


def _start_button(parent, label="Start"):
    return etree.SubElement(
        parent, "button", name="action_mobile_record_start",
        string=label, type="object", attrib={"class": "btn-success"},
        invisible="date_start or date_end",
    )


def _adapt_stock_page(page):
    """Inventory: only the material lines, product and quantity."""
    for listing in page.xpath(".//field[@name='stock_request_ids']"):
        # New lines are always material taken out (outbound), dated now
        # (the expected date defaults to now in stock_request).
        listing.set("context", "{'default_direction': 'outbound'}")
        for sub in listing.xpath("./list"):
            sub.set("editable", "bottom")
            for field in sub.findall("field"):
                if field.get("name") not in STOCK_REQUEST_COLUMNS:
                    field.set("column_invisible", "True")
                    # groups would drop the field from the view for some
                    # users; keep it so its onchange values are saved.
                    field.attrib.pop("groups", None)
                elif field.get("name") == "product_id":
                    field.set("options", "{'no_create': True, 'no_open': True}")
    # The technician submits his own list when it is complete: keep the
    # Submit button (already translated) and the request state, under the
    # material lines.
    submit = page.xpath(".//button[@name='action_request_submit']")
    has_stage = bool(page.xpath(".//field[@name='request_stage']"))
    # Hide everything else of the tab (other request buttons, warehouse,
    # stock moves); still loaded, not removed.
    for child in list(page):
        if child.tag == "field" and child.get("name") == "stock_request_ids":
            continue
        child.set("invisible", "True")
    if submit:
        box = etree.SubElement(page, "div", attrib={"class": "o_fsm_mobile_request"})
        if has_stage:
            etree.SubElement(box, "label", attrib={"for": "request_stage"})
            etree.SubElement(
                box, "field", name="request_stage", readonly="1", widget="badge",
                attrib={"class": "ms-2"},
            )
        button = submit[0]
        button.getparent().remove(button)
        # No button while there is nothing to submit.
        button.set("invisible", "request_stage != 'draft' or not stock_request_ids")
        button.set("class", "btn-primary w-100 mt-2")
        box.append(button)


def scroll_arch(arch, labels=None):
    # Labels are passed in already translated (the arch is built after
    # Odoo's own view translation step).
    labels = {
        "start": "Start", "stop": "Stop", "pause": "Pause", "resume": "Resume",
        **(labels or {}),
    }
    root = etree.fromstring(arch.encode() if isinstance(arch, str) else arch)
    _adapt_header(root)
    notebooks = root.xpath(".//sheet//notebook[not(ancestor::field) and not(ancestor::notebook)]")
    for notebook in notebooks:
        pages = list(notebook)
        names = {_page_key(p) for p in pages if p.tag == "page"}
        has_activities = "activities_page" in names
        has_execution = "execution_page" in names
        has_stock = "stock" in names
        # Start sits between Assigned To and Description when the
        # Description block exists; otherwise in the Execution section.
        description = root.xpath(
            ".//sheet//group[@name='description_grp'][not(ancestor::notebook)]"
        )
        start_on_top = bool(description) and has_execution
        if start_on_top:
            start_box = etree.Element(
                "div", attrib={"class": "o_fsm_mobile_time_buttons o_fsm_mobile_start"}
            )
            _start_button(start_box, labels["start"])
            description[0].addprevious(start_box)
        notebook.tag = "div"
        notebook.set("class", "o_fsm_mobile_scroll")
        for page in pages:
            if page.tag != "page":
                continue
            name = _page_key(page)
            title = page.get("string", "")
            page.tag = "div"
            page.attrib.pop("string", None)
            page.set("class", "o_fsm_mobile_section")
            if name not in SECTIONS:
                page.set("invisible", "True")
                continue
            if name == "wheelsets_overview":
                buttons = page.xpath(".//button[@name='action_open_equipment']")
                for button in buttons:
                    button.getparent().remove(button)
                hidden = etree.Element("div", invisible="True")
                for child in list(page):
                    hidden.append(child)
                page.append(hidden)
                for button in buttons:
                    page.append(button)
            elif name == "planning_page":
                targets = page.xpath(".//field[@name='scheduled_date_start']")
                for field in targets:
                    field.getparent().remove(field)
                hidden = etree.Element("div", invisible="True")
                for child in list(page):
                    hidden.append(child)
                page.append(hidden)
                group = etree.SubElement(page, "group")
                for field in targets:
                    group.append(field)
            elif name == "activities_page":
                for listing in page.xpath(".//field[@name='order_activity_ids']/list"):
                    listing.set("editable", "bottom")
                    for field in listing.findall("field"):
                        if field.get("name") not in ("name", "quantity"):
                            field.set("column_invisible", "True")
                    for button in listing.findall("button"):
                        if button.get("name") != "action_done":
                            button.set("invisible", "True")
                # Stop comes after the Activities section (or after
                # Inventory when that section follows).
                if has_execution and not has_stock:
                    _stop_box(page, labels)
            elif name == "stock":
                _adapt_stock_page(page)
                if has_execution:
                    _stop_box(page, labels)
            elif name == "execution_page":
                hidden = etree.Element("div", invisible="True")
                for child in list(page):
                    hidden.append(child)
                page.append(hidden)
                stop_here = not has_activities and not has_stock
                if start_on_top and not stop_here:
                    # Nothing left to show in this section.
                    page.set("invisible", "True")
                    continue
                if not start_on_top:
                    buttons = etree.SubElement(
                        page, "div", attrib={"class": "o_fsm_mobile_time_buttons"}
                    )
                    _start_button(buttons, labels["start"])
                if stop_here:
                    _stop_box(page, labels)
            if title:
                heading = etree.Element("h2", attrib={"class": "o_fsm_mobile_heading"})
                heading.text = title
                page.insert(0, heading)
        ordered = sorted(pages, key=lambda p: SECTIONS.index(_page_key(p))
                         if _page_key(p) in SECTIONS else len(SECTIONS))
        for page in ordered:
            notebook.append(page)
    return etree.tostring(root, encoding="unicode")
