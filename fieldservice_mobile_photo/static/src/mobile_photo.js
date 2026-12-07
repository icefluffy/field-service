/** @odoo-module **/
/* Copyright 2026 TI-Consulting
 * License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl). */
import { Component, useRef, useState } from "@odoo/owl";
import { _t } from "@web/core/l10n/translation";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { standardWidgetProps } from "@web/views/widgets/standard_widget_props";

const MAX_SIDE = 1600;
const JPEG_QUALITY = 0.8;

function loadImage(file) {
    return new Promise((resolve, reject) => {
        const url = URL.createObjectURL(file);
        const img = new Image();
        img.onload = () => {
            URL.revokeObjectURL(url);
            resolve(img);
        };
        img.onerror = () => {
            URL.revokeObjectURL(url);
            reject(new Error("image"));
        };
        img.src = url;
    });
}

/** Shrink a camera photo to at most MAX_SIDE px, as JPEG base64. */
async function resizePhoto(file) {
    const img = await loadImage(file);
    const scale = Math.min(1, MAX_SIDE / Math.max(img.naturalWidth, img.naturalHeight));
    const canvas = document.createElement("canvas");
    canvas.width = Math.round(img.naturalWidth * scale);
    canvas.height = Math.round(img.naturalHeight * scale);
    const ctx = canvas.getContext("2d");
    ctx.fillStyle = "#fff";
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
    const dataUrl = canvas.toDataURL("image/jpeg", JPEG_QUALITY);
    const base = (file.name || "photo").replace(/\.[^.]*$/, "") || "photo";
    return {
        name: `${base}.jpg`,
        mimetype: "image/jpeg",
        data: dataUrl.split(",")[1],
    };
}

export class FsmMobilePhoto extends Component {
    static template = "fieldservice_mobile_photo.FsmMobilePhoto";
    static props = { ...standardWidgetProps };

    setup() {
        this.orm = useService("orm");
        this.notification = useService("notification");
        this.inputs = { camera: useRef("camera"), gallery: useRef("gallery") };
        this.state = useState({ busy: false });
    }

    get busyLabel() {
        return _t("Uploading photos...");
    }

    get cameraLabel() {
        return _t("Take photo");
    }

    get galleryLabel() {
        return _t("Choose photos");
    }

    open(which) {
        if (!this.state.busy) {
            this.inputs[which].el.click();
        }
    }

    async onFilesChosen(ev) {
        const files = [...(ev.target.files || [])].filter((f) =>
            (f.type || "image/").startsWith("image/")
        );
        ev.target.value = "";
        if (!files.length) {
            return;
        }
        const record = this.props.record;
        this.state.busy = true;
        try {
            // Save first so typed text is kept and a new order gets an id.
            if (!(await record.save())) {
                return;
            }
            const photos = [];
            for (const file of files) {
                try {
                    photos.push(await resizePhoto(file));
                } catch {
                    this.notification.add(_t("The photo could not be read."), {
                        type: "danger",
                    });
                }
            }
            if (!photos.length) {
                return;
            }
            await this.orm.call("fsm.order", "mobile_add_photos", [
                [record.resId],
                photos,
            ]);
            await record.load();
            this.notification.add(
                photos.length === 1
                    ? _t("Photo added to the solution.")
                    : _t("Photos added to the solution."),
                { type: "success" }
            );
        } finally {
            this.state.busy = false;
        }
    }
}

registry.category("view_widgets").add("fsm_mobile_photo", {
    component: FsmMobilePhoto,
});
