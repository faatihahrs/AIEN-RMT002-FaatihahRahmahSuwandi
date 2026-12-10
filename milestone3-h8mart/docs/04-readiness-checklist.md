# 04 · Governance and readiness checklist


## Verified VPS status — 10 December 2026, 17:03 WIB

WF5 passed: controlled source execution **1404** returned 500; central handler **1405** succeeded; Mock Notification **4** contains `VPS-WF5-CLOSE-20261210`. Payment calls stayed at three. The changed-quantity order conflict returned 409. All three temporary verification endpoints now return 404, schedules remain disabled, and no Finance execution is waiting. The temporary SSH listener on 2222 was stopped. HTTPS health is 200, Console requires authentication (401), and public MCP/missing-token production requests are blocked (403). Current external checks are in deployment evidence 34. Final readable screenshots, monitoring evidence, usage/submission review remain separate closeout items; no guaranteed score or completed assessor submission is claimed.

Owner: Faatihah Rahmah Suwandi. Updated 10 December 2026. “Passed locally” means evidence exists for that test; it does not mean production certification. Older VPS results from 4–8 December are historical.

## Access and governance

| Check | Status and evidence |
| --- | --- |
| Private credentials | n8n Credentials and ignored `.env`; portable exports use placeholders. Never publish webhook tokens, API keys or signed approval links. |
| Database roles | Separate writer and read-only scoped tools. One-time owner migrations run outside n8n; runtime credentials have no CREATE grant. |
| Webhook authentication | Local missing/wrong token checks return 403; evidence/safeguards/27-final-local-smoke.json. |
| Merchant access | Trusted shop context and scoped MCP calls; cross-shop access denied. Private-chat mapping is prepared, not live incoming Telegram. |
| Finance identity | Local signed Wait decisions tested. URL actor is not independent Telegram identity proof. Future native callback must verify actual sender and allowlist. |
| Export/evidence text | Latest reviewed text/export scan passed: evidence/safeguards/29-final-export-review.json. This does not replace visual screenshot review. |
| Ownership | Workflow owner/purpose/dependencies/failure notes and milestone tag recorded; evidence/governance/01-owner-tags-review.json. |

## Existing systems and failure response

| System | Connection | Failure response / owner |
| --- | --- | --- |
| Merchant Stock API | Private HTTP, X-Api-Key; simulated | Three attempts, preserve old values, block affected shop, dead-letter and continue. Ops. M004 transient, M007 slow and M009 permanently failing are fixture behaviour. |
| Mock Payment | Private HTTP, auth and stable idempotency key | Review uncertain outcomes before another attempt; never clear ledger or restart mock to force recovery. Ops/Finance. |
| Notification/Telegram | Private mock endpoint / outbound Bot API | Uncertain delivery waits for review. Notification-only retry must not pay again. Ops/CS. |
| PostgreSQL | Private Docker network | Healthcheck and safe alert; restore verified backups. Instance owner. Single instance, no HA. |
| OpenAI | Existing private credential | Output validation and provider-failure CS escalation. Key owner/CS. No production SLA claimed. |
| Incoming Telegram | Public HTTPS required | Unpublished locally. One receiver must route merchant messages and Finance callbacks. |

## Local verification

| Area | Result and evidence |
| --- | --- |
| Database safeguards | 68 isolated cases passed, including concurrency, thresholds, expiry and uncertainty; see evidence/safeguards/README.md. |
| Merchant AI | Ten dev-set and six purchasing cases passed through actual tools; 19-final-local-ai.json. Nine focused guards: 20-focused-guard-tests.json. |
| Finance lifecycle | Approve, decline and replay checks: 21-local-finance-lifecycle.json. Invalid actor stays pending; later valid approval pays once: 28-invalid-finance-decision-wait.json. |
| Final stock/payment checks | Six isolated cases including confirmation, cross-shop denial and amount mismatch: 22-confirmation-and-final-check.json. |
| Digest | Actual scoped MCP cancellation reasons and independent SQL agreement: 23-digest-mcp-sql.json. |
| Unconfirmed answers | Saved quantities are not confirmed availability; three checks: 24-unconfirmed-and-access-answers.json. |
| Stock runs and alerts | Two runs keep 205 unique records, 11/12 shops, 188 refreshed; controlled failure invokes WF5: 25-final-stock-and-alerts.json. Actual final manual WF1 execution 656 succeeded. |
| Purchase handoff | CS ticket without order/payment creation: 26-purchase-handoff-only.json. |
| HTTP smoke | Auth, invalid events, unknown order and inactive test endpoints: 27-final-local-smoke.json. |
| Recovery messages | Private test-customer delivery acknowledged locally. This is separate from merchant private-chat ingress. |
| Monitoring | Historical local heartbeat/watchdog and zero/slow tests exist in evidence/wf5 and evidence/wf1. No fresh full Kuma Up/Down cycle is claimed in the final review. |

All evidence filenames above are under `evidence/safeguards/` unless stated otherwise. These checks are not one combined test-suite count; several use different fixtures and environments. See [evidence index](../evidence/safeguards/README.md).

## Current workflow state

WF1–WF5 and shared notice delivery are published locally. WF1 stock, digest and watchdog schedules are disabled. Manual review/reconciliation tools, private Telegram Trigger and temporary harnesses remain unpublished. Do not enable a localhost Telegram Trigger.

Stock confirmation does not age-expire while assessment schedules are stopped. Orders still require a previously valid confirmation; M009 remains blocked. Inventory reservation is outside scope.

## Remaining submission work

| Item | Status / next step |
| --- | --- |
| Two environment guides | Written: [local](07-local-guide.md), [VPS](08-vps-guide.md). Deployment and core tests completed. |
| Canvas and Executions screenshots | Draft local files exist, but narrow captures are not final. Complete wide/readable WF1–WF5 and business-result screenshots; inspect secrets visually. |
| Current public HTTPS | Current HTTPS and access-boundary checks passed; see deployment evidence 34. |
| Real private Telegram and Finance buttons | Pending HTTPS integration, one bot receiver, real sender/allowlist checks, approve/decline/repeat tests. |
| Backup/restore | Historical database restore and SQLite integrity checks exist. Full restore of this version onto a new host and automatic daily backups are not claimed. |
| Complete actual LLM usage cost | Pending; document 02 contains estimates, not full billing measurements. |
| Public repository and assessor access | Pending final secret/evidence review; no remote repository is claimed as configured. Share assessment tokens privately. |

After evidence collection, follow `guide/submission.md`: keep required webhooks published and disable repeated schedules. Adjust monitoring for intentional pauses; keep VPS available during marking once deployed. A passing local test set cannot guarantee a score.

## Visible WF1 checks — local update

The stock summary now has three explicit IF nodes: **Ada Merchant Gagal?**, **Terlalu Lambat?**, and **Ada Produk Habis Baru?**. True branches prepare the corresponding warning; false branches continue. The final message uses those prepared fields, while the existing queued-alert delivery remains unchanged. Validation and saving remain together in `ops.apply_shop`. The existing usable-record gate and zero-record failure remain visible. Schedules stay disabled.

Local verification is recorded in `evidence/safeguards/30-visible-stock-checks.json` (12 routing combinations plus authentication) and `31-visible-stock-pipeline.json` (full stock branch). These are local tests, not VPS evidence.

## Visible order routing — local update

**Routing Keputusan Order** now follows the unchanged atomic `ops.place_order` call. Seven named business outputs lead to separate HTTP response nodes: accepted, accepted with low stock, shortage, unconfirmed, changed order ID, other 409 review/correction and database validation 422. Input validation keeps its own 422 response. An unexpected-result fallback returns 500/review required rather than dropping the request. Existing readable response bodies are preserved for business results.

Evidence: `32-visible-order-routing.json` tests the exact Switch/response nodes with ten synthetic decisions, including legacy review and the unexpected-result fallback. `33-visible-order-routing-live.json` verifies the actual local published endpoint, simultaneous repeats and database row counts. No payments or VPS changes are part of these tests.

## Visible digest validation — local update

The previous combined validation Code node is replaced by **Digest Ada Data?** and a separate **Gagal: Digest Kosong** failure node. Scoped MCP, verified assembly and Telegram delivery are preserved. The optional Notification API copy is deliberately excluded. Local populated-path results matched independent SQL; the isolated empty-data fixture failed before MCP/send and invoked WF5. See `evidence/safeguards/34-visible-digest-checks.json`. No core data was changed to create the empty fixture.

## WF5 optional notification copy — local update

Added **Kirim Alert Notification** after Telegram, sending the same prepared Ops alert to the existing Mock Notification API. A controlled workflow error invoked the actual central Error Trigger; Telegram and HTTP notification completed, with exactly one new notification. Evidence: `evidence/safeguards/35-wf5-notification-copy.json`. No payments or VPS work. This optional copy does not replace Telegram or claim independent delivery if Telegram fails first.

## Documentation audit and evidence navigation

The [requirement-to-evidence map](09-requirement-evidence-map.md) maps all seven assessment areas to files and explicit remaining work. Each wf1–wf5 evidence folder now contains a numbered `39-local-evidence-index.md`. Older WF2/WF3 integration-pending statements were updated to distinguish historical results from completed local MCP work. The solution README includes authenticated Bash and PowerShell 7 verification commands. These documentation changes do not complete missing screenshots, actual token billing, current HTTPS or real Telegram ingress.

## Local editor canvas refresh

Forty updated local overview/section/detail images are indexed in the [canvas gallery](../evidence/LOCAL-CANVAS-GALLERY.md). They include visible stock checks, order response routing, digest failure, assistant/purchasing help, prepared chat adapter, Finance/payment protections and the WF5 notification copy. These are design captures; they do not claim every draft is published or every screenshot shows executed green nodes. No workflows, payments, schedules or VPS actions were triggered to capture them.

## VPS verification update — 10 December 2026

See [VPS closeout progress](../evidence/deploy/CLOSEOUT-PROGRESS.md) and deployment records 16–30 for current results. Stock sync, invalid inputs, private merchant conversation, scoped cancellation facts, delivered digest, native Finance approve/decline and payment replay protection have current VPS evidence. The latest closeout also confirms shortage 409, unconfirmed stock 503, one order after equivalent replay, other-merchant escalation, purchase-to-CS with zero order/payment changes and reader INSERT privilege false. Changing only client total_amount returns the saved replay because totals are server-derived; the conflict test must change quantity or other actual order identity. Controlled WF5 and temporary-hook cleanup passed in deployment evidence 33–34; final screenshot review continues. No guaranteed score or completed assessor submission is claimed.

Current browser capture progress: [VPS capture tracker](../evidence/VPS-CAPTURE-PROGRESS.md) and [WF5 VPS evidence](../evidence/wf5/49-vps-evidence-index.md). Current VPS UI captures are indexed in the gallery, including Console notification 4. Actual Ops chat-only capture remains pending; API receipts are explicitly distinguished.

## Final monitoring and usage audit — 10 December 2026

[Audit 37](../evidence/deploy/37-vps-monitoring-usage-audit.json) confirms all required workflows active, WF1–WF4 linked to WF5, no waiting executions, and healthy service containers. Kuma contains Up/Down history; the latest Down follows the intentional schedule freeze and is explained in [monitoring notes](../evidence/wf5/54-vps-monitoring-audit.md). Saved AI records contain prompt estimates only; complete completion/billing measurement is unavailable. See [usage review](../evidence/deploy/39-model-usage-review.md). Dated ROI/TCO costs remain assumptions.
