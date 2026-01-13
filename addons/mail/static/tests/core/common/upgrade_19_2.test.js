import { describe, expect, test } from "@odoo/hoot";
import {
    assertMessagingMenuTurnOnNotification,
    click,
    contains,
    defineMailModels,
    patchBrowserNotification,
    start,
    startServer,
} from "@mail/../tests/mail_test_helpers";
import { makeRecordFieldLocalId } from "@mail/model/misc";
import { toRawValue } from "@mail/utils/common/local_storage";
import { Store } from "@mail/model/store";

describe.current.tags("desktop");
defineMailModels();

test("'Turn on notification' messaging menu item is dismissed", async () => {
    const pyEnv = await startServer();
    pyEnv["discuss.channel"].create({ name: "General" }); // dummy channel for proper awaiting for negative assertion
    localStorage.setItem("mail.user_setting.push_notification_dismissed", "true");
    patchBrowserNotification("default");
    const IS_NOTIFICATION_PERMISSION_LS = makeRecordFieldLocalId(
        Store.localId(),
        "isNotificationPermissionDismissed"
    );
    await start();
    await click(".o_menu_systray i[aria-label='Messages']");
    await assertMessagingMenuTurnOnNotification({
        initAwaitingFn: () => contains(".o-mail-NotificationItem:has(:text('General'))"),
        isPresent: false,
    });
    expect(localStorage.getItem(IS_NOTIFICATION_PERMISSION_LS)).toBe(toRawValue(true));
    expect(localStorage.getItem("mail.user_setting.push_notification_dismissed")).toBe(null);
});
