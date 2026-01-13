import { animationFrame } from "@odoo/hoot-mock";
import {
    defineWebsiteModels,
    getWebsiteBuilderIframe,
    setupWebsiteBuilderWithSnippet,
} from "@website/../tests/builder/website_helpers";
import { contains } from "@web/../tests/web_test_helpers";
import { expect, test } from "@odoo/hoot";

defineWebsiteModels();

test("past date: end message is not shown and countdown remains visible", async () => {
    const { iframeInteractionAPI, restartInteraction } = await setupWebsiteBuilderWithSnippet(
        "s_countdown",
        {
            enableEditInteractions: true,
            interactionWhitelist: ["website.countdown"],
            openEditor: true,
        }
    );

    await iframeInteractionAPI.waitForReady();
    // Give time for interactions to attach to elements
    await animationFrame();

    const iframe = getWebsiteBuilderIframe();
    const iframeDoc = iframe.contentDocument;

    await contains(":iframe .s_countdown").click();
    await contains(".o_customize_tab [data-label='Due Date'] .o-hb-input-base").click();
    const previousDateEl = document.querySelector(".o_popover .o_select_start").previousSibling;
    previousDateEl.click();
    const applyBtnEl = document.querySelectorAll(
        ".o_popover .o_datetime_picker .o_datetime_buttons button"
    );
    applyBtnEl[1].click();

    // Restart the countdown interaction to pick up the new date
    const countdownEl = iframeDoc.querySelector(".s_countdown");
    if (restartInteraction && countdownEl) {
        await restartInteraction(countdownEl);
        await animationFrame();
    }

    expect(":iframe .s_countdown_end_message:not(.d-none)").toHaveCount(0);
    expect(":iframe .s_countdown_canvas_flex canvas:not(.d-none)").toHaveCount(4);
});
