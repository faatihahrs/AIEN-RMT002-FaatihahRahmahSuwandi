# Participant screenshot checklist

Updated 10 December 2026. Local test JSON is available, but final screenshots are incomplete. Images supplied in `assets/` are instructor examples, not participant evidence. See the [local guide](../docs/07-local-guide.md) and [future VPS guide](../docs/08-vps-guide.md).

## Current local captures

| Workflow | Local editor | Existing draft | Still needed |
| --- | --- | --- | --- |
| WF1 | http://localhost:5678/workflow/YJX2VMM8C7a1DccI | wf1/21-local-final-executions.jpg | Wide full canvas and readable Executions |
| WF2 | http://localhost:5678/workflow/SsoNv1JR9wLSPgyi | wf2/20-local-final-canvas.jpg and 21-local-final-executions.jpg | Wider readable final captures |
| WF3 | http://localhost:5678/workflow/3eEMd5zyAwomfk6b | wf3/20-local-final-canvas.jpg and 21-local-final-executions.jpg | Wider readable final captures |
| WF4 | http://localhost:5678/workflow/Rs2xxjwZmx1bEnMv | wf4/20-local-final-canvas.jpg and 21-local-final-executions.jpg | Wider readable final captures |
| WF5 | http://localhost:5678/workflow/u45u6fvoRfmuOlYh | wf5/20-local-final-canvas.jpg and 21-local-final-executions.jpg | Wider readable final captures |

The narrow draft images are not final submission evidence. Save final images under the matching workflow folder with clear local/VPS names. Use a completed execution and show publication state where relevant. WF2 runs through MCP; WF5 should show a successful handler for an actual controlled failure. Do not run another refund just for a screenshot.

## Business-result captures

- WF1: the new visible failed-shop, slow-run and new-stock-out IF nodes with their warning preparation branches; Validate and Save Merchant Stock input/result, catalogue Merge with product ID, two Sync runs and duplicate-key query returning no rows; readable Ops digest. Show **Digest Ada Data?** and the separate **Gagal: Digest Kosong** branch; capture a populated MCP execution and independent SQL agreement without scope tokens.
- WF1 order branch: unchanged atomic check/save, **Routing Keputusan Order**, and separately labelled HTTP response nodes. Use existing local test executions for accepted, low-stock, 409, 503 and 422 paths.
- WF2: scoped tool parameters and output from a real agent execution, without capability tokens.
- WF3: factual answer, structured output, purchasing stock explanation plus CS ticket, and controlled provider fallback.
- WF4: pending approval, approve/decline outcomes and matching ledger/reference. Local signed links are not native button proof. Capture final-check review status if documenting that safeguard.
- WF5: four-node central handler including **Kirim Alert Notification**; matching Telegram alert and Console Mock API Notification entry (`LOCAL-WF5-FORMAT`, execution 723 / notification ID 12); safe error alert with business key and dead-letter entry; Kuma Up/Down. Historical monitor evidence is separate from a fresh final test.

Use evidence/safeguards/19–29 and existing Executions as the starting point. Do not present an old fixture replay as a fresh payment or stock decision.

## HTTPS-dependent evidence — pending

After VPS authorisation and successful integration, capture current HTTPS, target Compose service status, real incoming private merchant chat, authorised native Finance buttons, declined/duplicate/unauthorised click handling and final payment state. Keep these separate from local screenshots. Current guides do not claim deployment or these checks complete.

## Before publishing

Inspect every image visually. Hide credential fields, header tokens, scope/capability tokens, Kuma push tokens, signed resume URLs and unrelated personal data. Text scans do not inspect screenshots. Prefer a clean recapture over putting a transparent shape over a secret.

Once evidence is complete, follow `guide/submission.md`: disable repeated schedules and republish without disabling required webhooks. Adjust monitors for an intentional pause. Review the public repository and share assessment access privately. Do not include tokens in the repository or class channel.

## Current capture session

Start with [WF5 execution 723 and notification 12](wf5/30-local-alert-verification.md). Follow [local capture progress](LOCAL-CAPTURE-PROGRESS.md); final images are not marked complete until visually reviewed.

## Latest canvas set

The [local canvas gallery](LOCAL-CANVAS-GALLERY.md) now links updated 40+ overview/section/detail captures for WF1–WF5 and WF3b. Earlier 20-series canvas files are historical drafts. Editor images demonstrate current design; completed executions and required business-result evidence remain separate. Some drafts show a Publish button; no publication action was performed during capture.

Current VPS screenshots: [reviewed gallery](VPS-SCREENSHOT-GALLERY.md). Eleven captures are saved; the actual Ops chat-only screenshot remains pending. API delivery receipts are labelled separately. See the VPS capture tracker for remaining monitoring/submission items.
