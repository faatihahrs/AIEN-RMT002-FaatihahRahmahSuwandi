# Local evidence index: Simulated compensation and Finance decisions

Owner: Faatihah Rahmah Suwandi. Updated 10 December 2026. Local verification and historical records are distinguished below. No VPS deployment is claimed.

| Requirement | Evidence files | What the result supports |
| --- | --- | --- |
| Earlier fixture payment/refund/decline/retry | [01-payment-notification-records.json](01-payment-notification-records.json); [02-verification.md](02-verification.md) | Historical local records retained |
| Business HTTP responses and concurrency | [15-wf4-http-responses.json](../safeguards/15-wf4-http-responses.json) | Business responses include pending, completed, replayed, rejected and review-required outcomes; concurrency tested |
| Current approve/decline and repeat protection | [21-local-finance-lifecycle.json](../safeguards/21-local-finance-lifecycle.json) | Approve execution 628; decline 631; repeated decisions do not pay again |
| Final amount mismatch and invalid decisions | [22-confirmation-and-final-check.json](../safeguards/22-confirmation-and-final-check.json); [28-invalid-finance-decision-wait.json](../safeguards/28-invalid-finance-decision-wait.json) | Mismatch stops payment; invalid actor remains pending |
| Reviewed recovery and notification-only retry | [10-payment-reconciliation.json](../safeguards/10-payment-reconciliation.json); [11-notification-retry-only.json](../safeguards/11-notification-retry-only.json) | Use original payment identity; notification retry must not call Payment |

## Screenshot work remaining

Capture three readable canvas sections and Executions, pending/resumed local Wait evidence, approved/refunded and declined ledger records, exact stored refund amount, voucher and repeat/retry proof. Hide signed resume links. Native Telegram identity/buttons remain pending HTTPS.

Canvas design alone is not execution evidence. Screenshot completeness and visual privacy review are tracked in [local capture progress](../LOCAL-CAPTURE-PROGRESS.md) and the [full checklist](../SCREENSHOT-CHECKLIST.md). Use existing executions; do not repeat payments solely for images.

## Updated canvas captures

New numbered **40+** overview and closer section screenshots are available in the [local canvas gallery](../LOCAL-CANVAS-GALLERY.md). Use these for the current design; the older numbered 20 canvas is historical. These editor views do not replace executed-node, Executions-list or business-result evidence.
