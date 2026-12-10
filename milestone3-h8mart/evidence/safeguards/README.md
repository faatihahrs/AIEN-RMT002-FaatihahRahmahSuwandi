# Local safeguard verification

These results concern the local n8n instance, not a new VPS deployment. Real provider calls used the existing authorized credentials and synthetic course data.

| Evidence | What it establishes |
|---|---|
| `01-database-tests.json` | 68 isolated database assertions, including simultaneous requests/decisions and exact policy boundaries |
| `02-n8n-http-tests.json` | Stock pipeline plus order 200/replay/409/503/422 behavior |
| `03-ai-dev-set.json` | All 10 supplied assistant cases passed via actual scoped MCP tools |
| `04-private-telegram-recovery.json` | Scripted M001 failure, real API recovery, acknowledged private reminder, then accepted new order |
| `05-n8n-payment-tests.json` | Voucher/refund, transient retry, permanent failure and no Payment calls on duplicate events |
| `06-guardrail-boundaries.json` | Eight guardrail boundary/invalid-output assertions |
| `07-final-http-verification.json` | Final stock pipeline; six simultaneous HTTP replays; conflict/auth and question validation; actual scoped answer |
| `08-vps-reachability.json` | Domain health check could not connect; no deployment performed |
| `09-central-error-workflow.json` | Controlled zero-stock aggregate triggered the central WF5 alert workflow successfully |
| `10-payment-reconciliation.json` | Lost-ack simulation reconciled using the same key, amount and provider reference, with no second refund |
| `11-notification-retry-only.json` | Forced notification failure after completed payment, then notification-only retry without another Payment call |
| `12-final-local-state.json` | Persisted confirmation state, unique stock counts, published workflow states and disabled schedules after restart |
| `13-manual-canvas-run.json` | Final actual WF1 manual canvas execution and shared delivery workflow both succeeded |
| `14-catalogue-merge.json` | Stockout records enriched with readable product names through the catalogue Merge path |

`local-test-fixtures/` contains sanitized temporary verification workflows, unpublished after testing. Do not publish these harnesses on the VPS as production endpoints. The scripted failure tests are labelled; they do not prove that the deliberately failing M009 recovered. No fresh Kuma Down/Up cycle is claimed by this evidence set; existing earlier monitoring evidence remains separate.

See `docs/06-safeguards.md` for setup, operator review, rollback and assessment limitations. Evidence of a passing known test is not proof that every possible sequence or AI answer is correct.

`15-wf4-http-responses.json` verifies business HTTP replies on the local WF4, including all three webhook paths, invalid and missing data, eligibility, completed replays, pending Finance, uncertain Payment, and concurrent requests. The intentional Payment failure still triggers WF5. The synthetic approval remains waiting; this run does not claim a new end-to-end Finance approval/resume test.

`16-readable-messages.json`: seven real local HTTP checks for readable message fields, including voucher/refund replays, declined/ineligible refunds, uncertain payment, and invalid order/event. Chat expressions also compiled; this update does not claim a new complete Telegram delivery or AI dev-set run.

`17-local-telegram-chat.json`: eight local routing/access/answer checks using simulated Telegram updates, plus one Telegram-acknowledged private welcome delivery. Actual WF3/MCP was used for authorized questions. No public incoming Telegram webhook is claimed. Test endpoints are unpublished.

Final local strengthening evidence (10 December 2026):

| File | What it proves |
|---|---|
| 19-final-local-ai.json | Ten milestone dev-set cases and six purchasing questions; real model and tools |
| 20-focused-guard-tests.json | Nine source-node tests: shop-ID guard, stock explanation/uncertainty, final refund response priority |
| 21-local-finance-lifecycle.json | Fresh local approve/decline, payment call counts and safe repeated resume URLs |
| 22-confirmation-and-final-check.json | Scoped reader confirmation rules, blocked/omitted/no-age-expiry, final amount mismatch creates no payment claim |
| 23-digest-mcp-sql.json | Actual MCP cancellation reasons and KPI comparison with independent SQL |
| 24-unconfirmed-and-access-answers.json | Final actual unconfirmed-stock answers and lowercase other-shop refusal |
| 25-final-stock-and-alerts.json | Two refreshed stock runs, 205 unique records, controlled zero-stock failure and WF5 completion |

Local canvas/Executions JPGs under wf2–wf5 and a cropped WF1 execution list are draft evidence from the participant’s own instance. The available browser panel is narrow. These do not replace a wide final submission capture, Finance before/after Telegram screenshots or full WF1 canvas. Signed resume URLs and Kuma tokens must not appear in public screenshots.

`26-purchase-handoff-only.json` confirms the helpful stock response creates a CS handoff without changing order count or calling Payment. `27-final-local-smoke.json` checks ordinary webhook behavior, authentication and disabled temporary endpoints after restart. `28-invalid-finance-decision-wait.json` verifies that an invalid local actor leaves Finance waiting, followed by one successful valid approval. Native Telegram identity remains a separate HTTPS-stage test.

### Visible stock checks — local only

- `30-visible-stock-checks.json`: actual n8n IF/Code routing, 12 combinations, exact 30-second boundary, HTML escaping and missing-auth rejection. No business writes in this harness.
- `31-visible-stock-pipeline.json`: full stock pipeline using the same nodes and real local supporting services; retained 205 unique stock keys and expected 11/12 shops / 188 refreshed records. Temporary test endpoints are unpublished after verification.

### Visible order routing — local only

- `32-visible-order-routing.json`: ten synthetic completed decisions through the actual Switch and response nodes; no business writes.
- `33-visible-order-routing-live.json`: main published WF1 endpoint, accepted/low-stock/rejected results, six simultaneous repeats, changed payload, unknown product/shop, invalid aggregate quantity, auth and saved-row checks. Only two synthetic accepted orders are created; no payments, reservations or stock edits. Temporary routing harness is unpublished afterwards.

### Visible daily digest validation — local only

- `34-visible-digest-checks.json`: populated branch uses actual scoped MCP and outbound Telegram, with counts/rates checked against independent SQL. A test-only empty input fails through the visible failure node before MCP or success delivery; WF5 handles the error. The temporary harness is unpublished after testing. No optional Notification API is added.

### WF5 optional notification copy — local only

- `35-wf5-notification-copy.json`: actual controlled source failure triggers WF5, Telegram and a single Mock Notification API copy. Inspect the Console Mock API tab for the matching business key. Temporary source endpoint is unpublished after verification.

### WF5 sample clarity and real delivery

- `36-wf5-example-formatting.json`: exact formatter tests for built-in sample detection, real keys/links, missing metadata, HTML escaping and readable line breaks; no sends.
- `37-wf5-real-alert-format.json`: real central Error Trigger delivery to Telegram and Mock Notification API for the controlled `LOCAL-WF5-FORMAT` failure. No payments.
