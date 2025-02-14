<<<<<<< HEAD
=======
import { HtmlViewer } from "@html_editor/components/html_viewer/html_viewer";
import { htmlField, HtmlField } from "@html_editor/fields/html_field";
>>>>>>> dee4868ca34d ([IMP] mail: preview notification templates)
import { onWillStart } from "@odoo/owl";
import { Pager } from "@web/core/pager/pager";
import { _t } from "@web/core/l10n/translation";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { referenceField, ReferenceField } from "@web/views/fields/reference/reference_field";

<<<<<<< HEAD
class MailTemplatePreviewRecordField extends ReferenceField {
    static components = {
        ...super.components,
=======
class MailTemplatePreviewBodyHtmlViewer extends HtmlViewer {
    updateIframeContent(content) {
        super.updateIframeContent(content);
        this.resizeIframe();
    }

    resizeIframe() {
        const iframe = this.iframeRef.el;
        // remove d-none before measuring height
        iframe.classList.remove("d-none");
        const height = Math.ceil(
            iframe.contentDocument.querySelector("html").getBoundingClientRect().height
        );
        iframe.style.height = height + "px";
    }
}
class MailTemplatePreviewBodyField extends HtmlField {
    static components = {
        ...super.components,
        HtmlViewer: MailTemplatePreviewBodyHtmlViewer,
        RecordSelector,
>>>>>>> dee4868ca34d ([IMP] mail: preview notification templates)
        Pager,
    };
    static template = "mail.MailTemplatePreviewRecordField";

    setup() {
        super.setup();
        this.notification = useService("notification");
        this.orm = useService("orm");

        if (this.currentResId) {
            onWillStart(async () => {
                this.records = [{ id: this.currentResId, display_name: this.props.record.data[this.props.name].display_name }];
                // Load other records to enable navigation
                const records = await this.orm.searchRead(
                    this.props.record.data[this.props.name].resModel,
                    [["id", "!=", this.currentResId]],
                    ["id", "display_name"],
                    { limit: 9 }
                );
                this.records.push(...records.map((r) => ({ id: r.id, display_name: r.display_name })));
            });
        }
    }

    get currentResId() {
        return this.props.record.data[this.props.name]?.resId || false;
    }

    set currentResId(value) {
        if (!value) {
            this.notification.add(_t("Please select a record to preview the template."), {
                type: "warning",
            });
            return;
        }

        this.props.record.update({
            [this.props.name]: {
                displayName: value.display_name,
                resId: value.id,
                resModel: this.props.record.data[this.props.name].resModel,
            },
        });
    }

    get pagerProps() {
        return {
            limit: 1,
            offset: this.records.findIndex((record) => record.id === this.currentResId) || 0,
            total: this.records.length || 0,
            onUpdate: ({ offset }) => {
                this.currentResId = this.records[offset];
            },
        };
    }

}

export const mailTemplatePreviewRecordField = {
    ...referenceField,
    component: MailTemplatePreviewRecordField,
};

registry.category("fields").add("mail_template_preview_record_field", mailTemplatePreviewRecordField);
