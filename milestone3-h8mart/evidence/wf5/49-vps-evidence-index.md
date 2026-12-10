# VPS evidence index — WF5

Verified 10 December 2026. These captures use the VPS, separate from local execution 723. Source execution **1404** deliberately fails; handler **1405** succeeds in 3.599 seconds. Notification **4** and Telegram message **535** contain `VPS-WF5-CLOSE-20261210`.

| Capture | What it proves |
| --- | --- |
| [WF5 execution 1405](50-vps-execution-1405.jpg) | Published handler, success status, all four executed nodes and execution list |
| [Alert context](50b-vps-alert-context-1405.jpg) | Actual source workflow, failed node, source ID 1404, business key and non-sample alert |
| [Controlled source 1404](50c-vps-controlled-source-1404.jpg) | Expected error in the deliberate source; source is now unpublished |
| [Notification API receipt 4](51b-vps-notification-api-receipt-4.jpg) | Mock Notification API returned ID 4 and the matching alert |
| [Telegram delivery receipt 535](52a-vps-telegram-receipt-535.jpg) | Telegram returned `ok: true`, message 535, destination H8Mart - Tim Ops |

These are authentic UI captures. The API receipts are labelled as receipts, not substitutes silently presented as Console or Telegram-chat screenshots.

## Remaining capture and review

- Console notification 4 is captured: [complete message row](51-vps-console-notification-4.jpg), [overview](51a-vps-console-mock-overview.jpg).
- Ops Telegram alert containing the business key, showing only chat content.
- Current monitoring evidence remains a separate requirement; this controlled error does not prove every Kuma Up/Down or slow/zero/empty scenario on this VPS.

See [verification results](../deploy/33-vps-wf5-and-cleanup-confirmation.json), [external cleanup check](../deploy/34-vps-final-external-smoke.json), and [capture manifest](../deploy/36-vps-wf5-browser-captures.json). [M009 current retry records](53-vps-console-M009-retries.jpg) also show three exhausted attempts. Provider calls remained three; schedules are disabled; all three temporary endpoints return 404.

[Ops chat proof](52-vps-ops-chat-alert.png) also includes the delivered daily digest. It confirms the real chat view, separate from API receipt 535.
