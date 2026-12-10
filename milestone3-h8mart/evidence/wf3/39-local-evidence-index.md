# Local evidence index: Merchant assistant, guardrails and CS handoff

Owner: Faatihah Rahmah Suwandi. Updated 10 December 2026. Local verification and historical records are distinguished below. No VPS deployment is claimed.

| Requirement | Evidence files | What the result supports |
| --- | --- | --- |
| Dev-set actual versus expected labels | [19-final-local-ai.json](../safeguards/19-final-local-ai.json); [03-final-dev-set-results.json](03-final-dev-set-results.json) | Current and historical results have separate dates; do not combine into a larger accuracy claim |
| Provider fallback and input validation | [05-input-guards-and-provider-fallback.json](05-input-guards-and-provider-fallback.json) | Controlled test evidence; no general provider-availability guarantee |
| Injection/access and uncertain stock | [20-focused-guard-tests.json](../safeguards/20-focused-guard-tests.json); [24-unconfirmed-and-access-answers.json](../safeguards/24-unconfirmed-and-access-answers.json) | Other-shop access refused; saved stock not presented as confirmed |
| Purchasing help and CS ticket | [26-purchase-handoff-only.json](../safeguards/26-purchase-handoff-only.json) | No order or payment created by the chat handoff |
| Telegram adapter | [17-local-telegram-chat.json](../safeguards/17-local-telegram-chat.json) | Simulated incoming updates and outbound acknowledgement only |

## Screenshot work remaining

Capture readable canvas/Executions, a structured answered result, CS ticket row plus CS group message, purchasing explanation and controlled fallback. Real incoming Telegram/foreign-chat rejection through an actual Trigger execution remains HTTPS-dependent.

Canvas design alone is not execution evidence. Screenshot completeness and visual privacy review are tracked in [local capture progress](../LOCAL-CAPTURE-PROGRESS.md) and the [full checklist](../SCREENSHOT-CHECKLIST.md). Use existing executions; do not repeat payments solely for images.

## Updated canvas captures

New numbered **40+** overview and closer section screenshots are available in the [local canvas gallery](../LOCAL-CANVAS-GALLERY.md). Use these for the current design; the older numbered 20 canvas is historical. These editor views do not replace executed-node, Executions-list or business-result evidence.
