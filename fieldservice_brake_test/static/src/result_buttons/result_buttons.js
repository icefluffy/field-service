/** @odoo-module **/
// Copyright 2026 TI-Consulting
// License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
//
// OK / Not OK buttons for the brake test, like the assessment buttons of the
// Inbound inspection. Used on the work item cards and for the result of the
// test. "Not done (mobile)" is only offered on the work items marked (M).
// Not OK on a work item card opens the item to enter a remark.
import { Component } from "@odoo/owl";
import { _t } from "@web/core/l10n/translation";
import { registry } from "@web/core/registry";
import { standardFieldProps } from "@web/views/fields/standard_field_props";

const OPEN_STATES = ["draft", "progress"];

const STYLES = {
    ok: { btnClass: "btn-success", outlineClass: "btn-outline-success" },
    not_ok: { btnClass: "btn-danger", outlineClass: "btn-outline-danger" },
    not_done: { btnClass: "o_fsm_bt_btn_skip_active", outlineClass: "o_fsm_bt_btn_skip" },
};

export class BrakeResultButtons extends Component {
    static template = "fieldservice_brake_test.BrakeResultButtons";
    static props = { ...standardFieldProps };

    get value() {
        return this.props.record.data[this.props.name];
    }

    /**
     * Fields on one2many kanban cards are always passed as readonly, so on a
     * card the lock follows the brake test itself: only open tests can be
     * edited. On the test form the readonly attribute of the field applies.
     */
    get isLocked() {
        const parent = this.props.record.evalContext.parent;
        return parent ? !OPEN_STATES.includes(parent.state) : this.props.readonly;
    }

    get isCard() {
        return Boolean(this.props.record.evalContext.parent);
    }

    get choices() {
        const data = this.props.record.data;
        return this.props.record.fields[this.props.name].selection
            .filter(([value]) => value !== "not_done" || data.mobile_skip)
            .map(([value, label]) => ({ value, label, ...STYLES[value] }));
    }

    /**
     * Open the work item in its form, exactly like tapping the card.
     * The kanban card component owns openRecord; walk up to it. Fall back to
     * a click on the card element.
     */
    openItem(card) {
        let node = this.__owl__.parent;
        while (node) {
            const props = node.component && node.component.props;
            if (props && typeof props.openRecord === "function" && props.record?.id === this.props.record.id) {
                return props.openRecord(props.record);
            }
            node = node.parent;
        }
        card?.click();
    }

    async onClick(ev, value) {
        if (this.isLocked) {
            return;
        }
        const card = ev.currentTarget.closest(".o_kanban_record");
        if (this.value !== value) {
            await this.props.record.update({ [this.props.name]: value });
        }
        if (value === "not_ok" && this.isCard && !this.props.record.data.note) {
            this.openItem(card);
        }
    }
}

export const brakeResultButtons = {
    component: BrakeResultButtons,
    displayName: _t("OK / Not OK buttons"),
    supportedTypes: ["selection"],
};

registry.category("fields").add("fsm_brake_result_buttons", brakeResultButtons);
