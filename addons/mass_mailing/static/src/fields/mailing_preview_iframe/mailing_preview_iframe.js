import { registry } from "@web/core/registry";
import { useBus } from "@web/core/utils/hooks";
import { useState, useEffect } from "@odoo/owl";
import { renderToFragment } from "@web/core/utils/render";
import { isBrowserSafari } from "@web/core/browser/feature_detection";

import { IframeWrapperField } from "@web/views/fields/iframe_wrapper/iframe_wrapper_field";

export class MailingPreviewIframe extends IframeWrapperField {
    static template = "mass_mailing.MailingPreviewIframe";

    setup() {
        super.setup();
        this.state = useState({
            isMobileMode: this.env.isSmall,
        });

        useEffect(
            () => {
                const links = this.iframeRef.el.contentDocument.body.querySelectorAll("a");
                for (const link of links) {
                    link.style.pointerEvents = "none";
                }
            },
            () => [this.props.record.data.preview_record_ref]
        );

        useBus(this.env.bus, "PREVIEW:CHANGE_MODE", ({ detail }) => {
            this.state.isMobileMode = detail.isMobileMode;
            this.updateIframeSize(detail.isMobileMode);
        });
    }

    get isBrowserSafari() {
        return isBrowserSafari();
    }

    renderHeadContent() {
        return renderToFragment("mass_mailing.IframeHead", this);
    }

    updateIframeSize(isMobileMode) {
        const iframe = this.iframeRef.el;
        iframe.contentDocument.head.appendChild(this.renderHeadContent());
        if (isMobileMode) {
            // same styling for mobile as we have in 'mass_mailing_iframe'
            iframe.style.width = "367px";
            iframe.style.height = "668px";
            iframe.style.transform = "";
        } else {
            // as modal width is not wide enough to display iframe in desktop mode,
            // we explicitly give desktop width to it.
            const desktopWidth = 1400;
            const containerWidth = document.querySelector(".modal-body").getBoundingClientRect().width;
            // need to scale down iframe, so that it fits in modal
            const scale = containerWidth / desktopWidth;
            iframe.style.width = `${desktopWidth}px`;
            iframe.style.transform = `scale(${scale})`;
            iframe.style.transformOrigin = "top left";
            iframe.style.height = "100vh";
        }
    }
}

export const mailingPreviewIframe = {
    component: MailingPreviewIframe,
    supportedTypes: ["html"],
};

registry.category("fields").add("mailing_preview_iframe", mailingPreviewIframe);
