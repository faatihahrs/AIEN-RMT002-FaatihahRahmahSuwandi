# Milestone 3 logic safeguards

Implemented and verified on local n8n first. These changes extend the supplied case: additional `ops` tables, stock-confirmation gating, HTTP 503 and optional recovery notifications. They are not claims of instructor approval. The supplied seed, Mock API and Compose files remain unchanged.

## What changed in plain English

Stock quantity and stock confirmation are different facts. WF1 keeps the last quantity if a shop fails, but stops new orders for that shop. A successful response confirms only the products it includes. An omitted product keeps its old quantity and timestamp but cannot be ordered until confirmed again.

A shop must be successfully checked once before taking new orders. Three exhausted HTTP attempts or an unusable response block it. Scheduled/manual stock runs restore eligible products. If schedules stop, previously confirmed products remain usable and monitoring warns Ops; age alone does not expire them. M009 always fails in the supplied simulator and stays blocked.

A refused order is not saved as an order. The explicitly mapped test customer can instead receive a private Telegram reminder after all requested quantities become available. Reminders last 24 hours, do not reserve stock and do not automatically buy anything.

## Install and rollback

1. Back up PostgreSQL and workflow exports privately. A pre-change local backup was created under `~/.local/share/h8mart-backups/`; it contains real configuration and must never be committed.
2. As database owner, run `docs/sql/01-safeguards.sql` through `06-finance-review-state.sql` in order. For this local setup, they were applied with `docker exec -i h8mart-ops-postgres-1 sh -c 'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"' < docs/sql/01-safeguards.sql` and the same command for each subsequent file. Runtime `ops_writer` retains no CREATE privilege. No owner credential was saved to n8n.
3. Import sanitized workflows and select existing credentials. Publish WF1–WF5 and the shared notice-delivery workflow. Keep review/reconciliation workflows manual and unpublished. WF1 schedules are deliberately disabled during local verification; its authenticated order webhook is published. Turn schedules on deliberately for an observed scheduled demonstration, or leave them off for the assessment freeze.
4. Set the private test customer mapping in `ops.test_customer_chats` through trusted owner/runtime configuration. Local C0100 maps to the user's authorized private test chat. Do not accept a chat ID from request text. This mapping is separate from the merchant allowlist.
5. Before rollback, stop new requests and check any `sending`/`unknown` payment or notice records. Restore the matching database backup and original workflow exports together. Never restore only the workflows while leaving incompatible gate state, and never repeat a payment just because a workflow was restored.

The pre-change workflows contain user edits and were preserved rather than replaced with instructor templates. Live credential IDs are excluded from portable exports.

## Enforcement and responses

| Rule | Enforcement | Evidence |
|---|---|---|
| Validate whole shop response before writing | `Validate and Save Merchant Stock` → `ops.apply_shop` | database malformed/empty/duplicate cases |
| Quantity, timestamp and confirmation commit together | Same function, one transaction | partial/mixed basket and old-result tests |
| A late older run cannot overwrite newer confirmation | monotonic observed run time under transaction lock | overlapping result test |
| New order gate and write use one transaction | `ops.place_order` | HTTP 503 and concurrent HTTP replays |
| Same ID plus changed purchase is a conflict | canonical customer/shop/note and combined SKU quantities | changed-note and changed-quantity tests |
| Equivalent replay returns original acceptance | stored original response/identity, or verifiable legacy items | replay after blocking, concurrent replay tests |
| Reminder expires after 24 hours | claim-time expiry/availability check | expiry and insufficient-recovery cases |
| Uncertain Telegram delivery requires review | outbox `unknown`, no automatic resend | database delivery-uncertainty test |
| Refund facts rechecked at final claim | `ops.finance_decision`, `ops.claim_payment` | changed amount/eligibility and parallel claims |
| MCP merchant access is enforced | database capability tied to trusted merchant | scoped tool denial plus actual AI dev set |
| AI output must be usable at confidence ≥0.8 | guardrail node, parser and CS fallback | exact threshold/empty evidence and dev set |

Order responses: authenticated valid sufficient-stock request = 200; confirmed insufficient stock = 409; unconfirmed shop/product = 503 (`reason: stock_unconfirmed`); changed purchase using an existing ID = 409 (`alasan: order_id_conflict`); invalid input = 422; missing/wrong authentication = 403. Unknown/inactive shop is invalid input; unknown SKU is not registered as an availability reminder. A legacy order without verifiable items returns `legacy_order_unverifiable`, not a guessed success.

Canonical order identity includes the original customer, shop, note and sorted combined SKU quantities. SKU case and repeated SKU lines normalize consistently; null/missing/empty note normalize to an empty note. Meaningful note text is preserved. Caller `total_amount` is ignored as before: the case calculates its own total from product prices plus the existing delivery fee.

## Stock and notice delivery

`ops.stock_gate` and `ops.product_confirmation` hold durable confirmation. `ops.stock_reminders` holds pending requests; `ops.notice_outbox` tracks delivery. A shared transaction lock keeps stock updates and order gating consistent. It deliberately favors correctness over throughput for this small lab; it is not a high-volume production design.

Ops gets a shop-block transition and a recovery transition, not one alert per refused order. New positive-to-zero stock events identify the merchant/SKU. Recovery does not imply that omitted products recovered. All-zero usable results fail the run and skip the success heartbeat; partial success only proves pipeline liveness.

The shared delivery workflow claims one notice, rechecks eligibility immediately before sending, and records Telegram's acknowledgement. Unknown outcomes remain `unknown`, alert Ops where possible and require manual review. A crash during sending becomes uncertain after two minutes on the next delivery pass. A reviewed resend checks the deadline and current availability again.

Manual Notice Review defaults to `notice_id=0`, `decision=review_only`. After inspecting the uncertain record and Telegram chat, an operator may choose `confirmed_delivered` or `resend_after_review`. It has no public webhook. Duplicate-free delivery cannot be guaranteed after an ambiguous provider acknowledgement; the workflow does not automatically resend that case. A failed Ops-channel send is itself visible in the outbox and cannot reliably announce its own failure through the same broken channel.

## Finance and payment safety

The full refund uses the case's stored order total only when payment status is captured. The mock does not provide an independent immutable captured-payment amount; this is a case assumption, not independent settlement proof. The approved proposal amount is compared again before payment. Unexpected mismatch or changed eligibility stops payment and flags review. Approvals have no business time expiry while pending; terminal decisions cannot be reversed with an old button.

Voucher tiers remain: positive delay ≤15 minutes = Rp10,000; >15 and ≤30 = Rp20,000; >30 = Rp30,000. Refund ≤Rp100,000 is automatic; larger refunds require Finance. A later increased delay keeps the original voucher and creates an Ops review alert; identical repeats do not create additional vouchers.

A payment claim prevents competing executions from both issuing a new payment. HTTP retries reuse the same key and original amount. Provider errors are treated conservatively as possibly uncertain. Manual Payment Reconciliation requires operator verification of the provider state, loads the original key/amount from the database and reuses them. Do not run it against an execution that may still be working. Retry Customer Notification Only contains no Payment node.

The Mock API keeps idempotency in memory. Restarting that container loses its payment memory; a same-key retry across such a restart is not safe to assume duplicate-free. Investigate the provider and ledger before reconciling. PostgreSQL and an external HTTP payment cannot be committed as one atomic transaction; an interruption can require reconciliation.

Local Finance uses the existing signed Wait resume link as the course's local fallback. Possession of that link authorizes the local test action; a query-string actor is not independent Telegram identity verification. The deployed VPS native variant integrates these final checks with actual Telegram sender verification; the local fallback is not used as a production identity guarantee. Pending execution retention and restart behavior need VPS verification before claiming indefinite button availability there.

## AI data access

WF3 creates a short-lived merchant capability from the authenticated trusted system context. WF2 checks that token against the requested merchant in PostgreSQL before returning tool data. The model cannot substitute another merchant using the same capability. Expired/missing/mismatched capability is rejected. Tokens stay in private runtime execution context; they are not portable configuration or public credentials. The shared system webhook still assumes a trusted caller; it is not a customer login system.

Input is validated before an AI request. Empty answers, blank evidence, invalid/nonfinite confidence and provider failures escalate. The existing OpenAI credential was reused under the user's prior authorization. The 10-case dev set was run with actual tool calls; known test success is not a guarantee against every possible model mistake.

## Test boundaries and remaining rollout

`docs/test-safeguards.py` runs destructive and competing cases only against `h8mart_safeguard_test`, an isolated clone. Recovery injection used the same state function; actual retry behavior used the unchanged supplied API. No claim is made that M009 recovered. The real private Telegram recovery demonstration used a clearly labelled scripted M001 failure followed by real API recovery and a successful new order.

Evidence is under `evidence/safeguards/`. Temporary authenticated verification workflows are local test harnesses, not required production endpoints, and are disabled after testing. Local tests do not prove current VPS availability or coach acceptance. No inventory reservation/reconciliation feature was added; two different orders may still pass the same saved quantity check. Coach acceptance of the 503 and extra support tables remains an external question.


### Readable messages (10 December 2026, local)

Stock summaries, daily digests, Finance requests, CS escalations, central errors and queued stock/Ops notices use short headings, spacing, icons and a clear next step. HTTP order and WF4 responses preserve their existing status/reason/amount/reference fields and add a plain-English `message`. The Console still displays JSON; Telegram renders actual line breaks. No new website or Console UI was introduced. AI answers are instructed to use short sentences, explain measures and match the question language without changing the required structured output or permitting unsupported claims.

Completed replays explicitly say no additional action was taken. Pending approval says nothing has been paid. Uncertain payments require review and do not claim definite failure. Recovery reminders say no order or reservation was created. Stock failures distinguish HTTP retry exhaustion from unusable reports. HTML escaping protects dynamic Telegram text. Existing sent Telegram messages and already waiting Finance requests keep their original text.

Validation: every message expression compiles; seven actual local HTTP response cases preserve statuses and include readable paragraphs (`evidence/safeguards/16-readable-messages.json`). No full new AI dev-set or fresh end-to-end Telegram delivery test was performed for this wording-only update. Schedules remained paused for that local wording-only update; subsequent VPS deployment is recorded separately in deployment evidence 16–36.


## Accepted final local improvements — 10 December 2026

Apply migrations 05 and 06 before the updated WF2/WF4 exports. `ops.merchant_stock_status` gives the reader a scoped SECURITY DEFINER read with a fixed search path; it does not grant direct gate-table access. Missing/expired/mismatched scope is refused. `saved_qty` is retained history; `available_qty` is null unless shop and product are confirmed. No age expiry was introduced.

The assistant uses MCP for its existing questions. For purchasing requests, the guarded own-shop branch reads the same scoped stock function and formats only verified database facts before creating a CS ticket. It supports product names/SKUs and clear positive whole-number quantities, flags missing/ambiguous items, and does not make orders or reservations. If an ordinary stock answer escalates, the same factual helper may explain uncertainty before the CS notice. Compensation, price-change, prediction and other-shop restrictions still apply.

A final refund mismatch now marks an approved ledger action failed and queues Ops review before a Payment claim can exist. WF4 gives explicit review reasons precedence in HTTP responses. Local fresh approval and decline cycles were completed through signed Wait URLs; each repeat kept Payment calls unchanged. This does not verify native Telegram actor identity.

The daily Ops digest now mints separate trusted merchant scopes and calls the WF2 cancellation tool through the standalone MCP Client for up to three merchants with the most cancelled/failed orders. Customer notes returned by the tool are not included in digest formatting; only reason/count fields are used. The result matched independent SQL.

Backups for this review are private under ~/.local/share/h8mart-backups/final-local-20261210. Temporary authenticated digest/stock/error harnesses were unpublished after verification. The shared bot’s incoming webhook was not changed. Draft local screenshots are deliberately not described as complete final submission evidence; a wide, readable final capture and public HTTPS verification remain necessary.
