# WF5 local central-alert verification

Owner: Faatihah Rahmah Suwandi. Test date: 10 December 2026. Environment: local n8n and supporting Docker services only.

## Purpose

Prove that a controlled source-workflow failure invokes the central Error Workflow, sends a readable Telegram alert and records the same alert in the Mock Notification API. This is a controlled test, not a real customer or payment incident.

## Actual result

| Item | Observed result |
| --- | --- |
| Central workflow | WF5, ID `u45u6fvoRfmuOlYh` |
| Central execution | 723, success; existence/status checked again before screenshot guidance |
| Source failure | Controlled Local Failure |
| Business key | `LOCAL-WF5-FORMAT` |
| Expected source HTTP | 500, because the test source deliberately raises an error |
| Expected handler outcome | Success, because both alert deliveries complete |
| Telegram | Kirim Alert Tim Ops completed in execution 723 |
| Mock notification | One new record, ID 12, channel `ops-alerts` |
| Notification title | 🚨 Workflow needs attention |
| Notification receipt time | 10 December 2026, 14:09:43 WIB (07:09:43 UTC) |
| Payment | None requested |
| Test endpoint afterwards | Unpublished; returns 404 |
| VPS | No changes |

The source's failure and WF5's success are consistent: the source fails deliberately, while its error handler succeeds in reporting it. A generic controlled source failure does not automatically create a dead-letter record; merchant/payment dead-letter handling is tested separately.

The built-in `Example Workflow` / `Example Error Message` preview is not evidence of an actual source failure. WF5 now labels that preview as sample data and removes its fake execution link. Missing real business keys are explained honestly rather than invented.

Machine-readable evidence: [real delivery](../safeguards/37-wf5-real-alert-format.json) and [formatter checks](../safeguards/36-wf5-example-formatting.json).

## Screenshots to capture from existing results

The following files were found and visually reviewed on 10 December 2026:

| Filename in this folder | What it must show | Current status |
| --- | --- | --- |
| `31-local-execution-723.png` | WF5 execution 723, Success and the four-node executed path | Accepted: ID 723, success, Published state and four green nodes readable |
| `32-local-console-notification-12.png` | Console Mock API Notification entry with key LOCAL-WF5-FORMAT and readable alert | Partial: correct ID/key visible, but row bottom is cut off. Edited close-up also cuts off the message. Recapture full relevant row |
| `33-local-telegram-alert.png` | Matching Ops Telegram message with real workflow, source step and business key | Correct complete alert visible, but recapture/crop for submission to remove unrelated chats, personal user-ID preview and old sample alerts |

Use the laptop's existing records; do not execute WF5's built-in sample or repeat a failure solely to obtain these images. No credentials, API headers, private tokens or unrelated chat messages should appear. A normal local execution link is useful context; a signed Finance resume link must stay private.

These captures prove central alert delivery only. Kuma Up/Down, slow-run warnings, retry and dead-letter records remain separate evidence items in the main checklist.

## Visual review notes

The matching Telegram message links to source execution **722**, while the central WF5 handler is execution **723**. This is expected: the alert links to the original failed source. Do not change the link to make the IDs match.

No workflow rerun is needed. For the Console, scroll inside the Notification API panel until row 12 is fully visible, then capture the complete relevant row and panel heading. For Telegram, capture only the H8Mart Ops header and the matching 14:09 controlled-test message, excluding the unrelated chat sidebar and sample messages. The original Telegram capture should not be included in the final public evidence set until replaced with a privacy-clean capture. Files have not been deleted or altered by this review.
