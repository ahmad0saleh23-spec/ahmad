import { BlockTab } from "@html_builder/sidebar/block_tab";
import { onMounted } from "@odoo/owl";
import { patch } from "@web/core/utils/patch";
import { useService } from "@web/core/utils/hooks";

patch(BlockTab.prototype, {
    setup() {
        super.setup();

        this.websiteService = useService("website");

        onMounted(() => {
            if (this.websiteService?.context?.newInstalledModule) {
                const { snippetTitle } = JSON.parse(
                    decodeURIComponent(this.websiteService.context.newInstalledModule)
                );
                if (snippetTitle) {
                    this._openSnippetGroupAfterInstall(snippetTitle);
                }
            }
        });
    },

    /**
     * Handles the post-installation of a snippet module.
     * Opens the corresponding snippet group dialog if a module was just installed.
     */
    async _openSnippetGroupAfterInstall(snippetTitle) {
        this.websiteService.context.newInstalledModule = null;
        const snippet = this._getSnippetByTitle(snippetTitle);
        if (snippet) {
            await this.onSnippetGroupClick(snippet);
        }
    },

    _getSnippetByTitle(snippetTitle) {
        return (
            this.snippetModel?.snippetGroups?.find((snippet) => snippet.title === snippetTitle) ||
            null
        );
    },
});
