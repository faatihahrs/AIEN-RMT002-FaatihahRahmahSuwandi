# Local guide: run and test H8Mart

Updated 10 December 2026. This guide describes the existing laptop setup. All payments are simulated. Nothing in this guide deploys to the VPS.

## 1. Open the right services

| Service | Open on the laptop | Purpose |
| --- | --- | --- |
| n8n | http://localhost:5678 | Edit workflows and inspect Executions |
| Console | http://localhost:8080/console | Send test events and inspect saved results |
| Uptime Kuma | http://localhost:3011 | Inspect the stock-sync heartbeat |
| PostgreSQL | localhost:5440 | Business database; use the existing private credentials |

The laptop reuses `phase3-n8n-1` and `phase3-task-runners-1`. Do not start a second n8n from the default milestone Compose file.

From the `h8mart-ops` repository directory, check the existing containers:

```bash
docker ps -a --format 'table {{.Names}}	{{.Status}}	{{.Ports}}'
docker compose -f compose.yaml -f reuse-n8n.yaml config --quiet
```

If supporting services are stopped, start only those services:

```bash
docker compose -f compose.yaml -f reuse-n8n.yaml up -d postgres mock-api postgrest uptime-kuma
```

If the existing n8n containers are stopped, start them:

```bash
docker start phase3-n8n-1 phase3-task-runners-1
```

These Docker commands also work in PowerShell 7. They assume the containers already exist. Use the original shared-stack configuration if they need rebuilding; this guide does not create a replacement n8n.

Check `docker network inspect h8mart-ops_default`. If `phase3-n8n-1` is absent, attach it once:

```bash
docker network connect h8mart-ops_default phase3-n8n-1
```

Use `h8mart-ops-postgres-1:5432` in local n8n PostgreSQL credentials. The shared stack has other services, so the short name `postgres` can be ambiguous here.

Do not recreate the Mock API during a payment investigation. Its payment idempotency memory is lost on restart, while the PostgreSQL ledger remains.

## 2. Check workflow state

WF1–WF5 and the shared stock-notice delivery workflow are published locally. The three WF1 schedules (stock sync, digest and watchdog) are disabled for the assessment freeze. Published webhooks still work.

The private Telegram chat adapter and manual review/reconciliation workflows stay unpublished. Temporary test endpoints also stay unpublished. Do not enable schedules just to test an HTTP endpoint.

For a fresh database only, initialise the provided seed through Compose, back up the database, then apply SQL migrations `docs/sql/01` through `06` in numeric order using the database owner outside n8n. The existing laptop already has them. Do not reset its seed or grant runtime credentials schema-owner rights. See [safeguards](06-safeguards.md) for installation details.

## 3. Save Console settings

Open **Settings** in the Console:

| Field | Local value |
| --- | --- |
| Base URL | `http://phase3-n8n-1:5678` |
| Mode | Production |
| Header name | `X-H8Mart-Token` |
| Header value | The private value after `WEBHOOK_TOKEN=` in `.env` |
| order.created | `h8mart-order-created` |
| Assistant | `h8mart-merchant-question` |
| delivery.late | `h8mart-compensation` |
| order.failed | `h8mart-compensation` |

WF4 also accepts the aliases `delivery-late` and `order-failed`. Enter only the path after `/webhook/`. Click **Simpan**, check the saved confirmation, then reload and verify the settings stayed saved. They belong to this browser.

The webhook token is not an OpenAI key. Select **H8Mart Webhook Auth** in n8n to check the matching header name. A hidden value beginning `__n8n_BLANK_VALUE_` is an editor placeholder, not the secret to copy.

## 4. Test stock saving

1. Open WF1. Select its manual stock trigger, **Test Sinkron Manual**, and run once. Choosing a manual trigger from the Execute menu may immediately start it.
2. Open the completed execution. Follow **Ambil Stok Merchant API** into **Validate and Save Merchant Stock**.
3. Read the input: one shop and its stock report. The node checks the whole report before saving it. Valid quantities and confirmation state are saved together in PostgreSQL through `ops.apply_shop`.
4. An invalid report is rejected as a whole for that shop. Old quantities remain, but new orders for the shop are blocked. After three failed API attempts, the error path records the failure and blocks the shop too.
5. A valid report confirms only products included in it. A product missing from that report remains unconfirmed; orders containing it are blocked.
6. Inspect **Merge**: it adds catalogue IDs and readable product names for reporting. The later **Upsert Stok dan Catat Sync Run** node records the run summary; the actual per-shop save happened earlier.
7. Follow the visible **Ada Merchant Gagal?**, **Terlalu Lambat?** and **Ada Produk Habis Baru?** decisions. Their true branches prepare warning text; their false branches continue without that warning. **Kirim Ringkasan Sinkron Tim Ops** assembles the prepared text into one readable summary. Existing queued alerts still go through **Deliver Pending Notices**.
8. In Console **Sync**, expect 11/12 shops and 188 refreshed records with the current simulator. M009 deliberately fails. Its 17 older rows are retained, giving 205 stock records overall.
9. Run again. The Sync history gains a run, but stock keys must not duplicate. Two runs with the same count alone are not complete duplicate proof; check the grouped keys too.

Run this read-only SQL in a database client, or a temporary PostgreSQL node using the existing reader credential:

```sql
SELECT COUNT(*) AS stock_rows FROM core.merchant_stock;
SELECT merchant_id, product_id, COUNT(*) AS copies
FROM core.merchant_stock
GROUP BY merchant_id, product_id
HAVING COUNT(*) > 1;
```

Expected for the current fixture: 205 rows and no duplicate-key results. Do not leave temporary test nodes connected to the normal workflow.

## 5. Test order responses

In **Picu Event**, use **Lihat** to inspect a fixture before sending it. For a new intake test, use **order_id baru**. Fixed fixture IDs may already have a saved result.

| Test | Expected result |
| --- | --- |
| Empty items | 422, invalid event; no order |
| Confirmed and sufficient stock | 200, accepted |
| Confirmed stock below requested quantity | 409, shortage |
| Unconfirmed shop or product | 503, stock unconfirmed; no order |
| Exact repeat of an accepted order | Original result with `replayed: true`; no second order |
| Same ID with changed request | 409, conflict |

A replayed acceptance does not retest today's stock. It returns the already accepted order. This explains why an old “stock empty” fixture ID can return 200/replayed. Check a new ID when testing a new stock decision.

In the execution canvas, **Cek Stok dan Catat Idempotent** still checks and saves atomically. **Routing Keputusan Order** then routes the completed decision to separate responses for accepted, low-stock, shortage, unconfirmed, conflicting ID, other review/correction, or database-invalid results. The existing input-validation 422 branch remains separate. An unexpected result has an explicit 500 review response. The Switch does not read or write stock.

No inventory is reserved or reduced by this milestone intake. Separate new orders can pass the same stock snapshot.

## 6. Test merchant answers

1. In **Tanya Merchant**, choose M003 and ask: “Kenapa order saya banyak batal kemarin?”
2. Expect the latest dataset date, not the laptop's real yesterday: currently 2 December 2026. M003 has 15 orders, 9 cancelled/failed, including 8 stock-out cases.
3. Inspect WF3 and its WF2 MCP calls. Numbers must come from that merchant's scoped tools.
4. Choose M005 and ask: “Saya mau pesan sabun 100 dan es krim 10 dong.” With the current confirmed fixture, expect soap 40 (short 60), ice cream 35 (enough for 10), and a CS ticket. No order, reservation or payment is created.
5. Ask for another merchant's data, a price change, a compensation promise or a prediction. Expect refusal or CS escalation, without invented facts.
6. Ask about M009 stock. Its saved quantity must not be presented as confirmed availability.

Every purchasing request is handed to CS after the stock explanation. The Console's confidence and `data_dipakai` fields are technical evidence; Telegram messages use the readable answer.

## 7. Test compensation and Finance

Use an existing fixture order in the Order tab. Do not generate a random new ID for a delivery/refund event: the original order must exist.

| Result | Response |
| --- | --- |
| Invalid event / unknown order | 422 / 404 |
| Eligible delay | 200 `voucher_issued`, amount and reference |
| Eligible captured refund up to Rp100,000 | 200 `refunded` |
| Refund above Rp100,000 | 202 `pending_approval` |
| Finance decline | 409 `rejected`, no Payment call |
| Ineligible refund | 409 `refund_not_eligible` |
| Uncertain payment result | Review required; investigate before another payment |
| Completed event repeated | Saved result, `replayed: true`; no extra payment |

Voucher tiers: positive delay up to 15 minutes → Rp10,000; over 15 through 30 → Rp20,000; over 30 → Rp30,000. A later greater delay does not issue another voucher; Ops reviews the change.

Local Finance messages use labelled **Approve refund / Decline refund** signed browser links. They are not native Telegram callback buttons. Keep them private. Approval remains pending until a valid decision; invalid decisions leave it waiting. The local actor query is not independent proof of Telegram identity.

Before paying, WF4 rechecks eligibility and the stored amount. An unexpected mismatch stops payment for review. Do not reset failed/unknown ledger records to force a retry. Use the manual reconciliation or notification-only retry workflow after investigation; a notification retry must never call Payment again.

Use existing test evidence when only collecting screenshots. Repeating a refund to obtain an image is unnecessary.

## 8. What Telegram can do locally

Outgoing Ops, CS and test-customer messages have been tested. The private-chat adapter was tested with simulated incoming updates. Real incoming chat and native Finance buttons are still pending HTTPS verification.

Do not click **Listen/Execute** on a localhost Telegram Trigger: Telegram requires a public HTTPS webhook. Do not publish both the merchant adapter and a separate Finance receiver for the same bot; they would compete for its single webhook. See the [VPS guide](08-vps-guide.md).

Recovery reminders apply only to the trusted private test-customer mapping. They expire 24 hours after the original request. They notify only when all requested quantities are confirmed and sufficient, and do not create an order. Uncertain delivery waits for Ops review before resending.

## 9. Diagnose common errors

| Message | Meaning and next step |
| --- | --- |
| HTTP 0 / ENOTFOUND n8n | Console cannot resolve that container name. Check the local Base URL and Docker network. |
| 404 webhook not registered | Check exact path, POST method, published workflow and Production mode. After startup, allow registration to finish. |
| 403 | Check the matching Header Auth token privately. |
| 422 for empty items | Expected validation result, not a broken connection. |
| 200 Workflow was started | Webhook replies too early; verify the current WF4 export uses business-result response nodes. |
| Telegram requires HTTPS | Incoming Telegram cannot register against localhost. Leave the adapter unpublished locally. |
| 503 stock unconfirmed | Business protection is working; inspect that shop's last valid update and run a fresh stock check. |

Production-mode runs appear in **Executions**, not as a live canvas animation. Test mode uses `/webhook-test/` and requires an active listener for that event.

## 10. Evidence and safe stopping

Read [readiness](04-readiness-checklist.md), [test evidence](../evidence/safeguards/README.md) and the [screenshot checklist](../evidence/SCREENSHOT-CHECKLIST.md). Latest local checks include Finance approve/decline/replay, invalid-decision waiting, MCP digest versus SQL, stock uniqueness and the no-order purchase handoff. These are documented results, not a claim that every production condition was tested.

Capture wide, readable screenshots from existing executions. Hide tokens, signed links, credential fields and unrelated personal information. Draft narrow screenshots do not complete submission evidence.

Keep schedules disabled during the assessment freeze and leave the webhooks published. Adjust monitoring for an intentional pause so it does not create false alarms. Previously confirmed shops remain open if checks are intentionally stopped; this does not claim their saved stock is fresh.

To pause the supporting services without deleting their data:

```bash
docker compose -f compose.yaml -f reuse-n8n.yaml stop postgres mock-api postgrest uptime-kuma
```

Stopping the shared n8n also stops other lab workflows. Coordinate that separately. Never use `down -v` as a normal stop. Preserve database backups, the n8n data volume and its encryption key together. See the [VPS guide](08-vps-guide.md) for the now-deployed environment; local and VPS evidence remain separate.

## Capture the daily digest branch

The visible **Digest Ada Data?** IF follows the KPI query. Its true branch continues through **Prepare Scoped Digest Merchants → Cancellation Reasons via MCP → Assemble Verified Digest → Kirim Digest Tim Ops**. Its false branch goes to **Gagal: Digest Kosong**, which raises an error for WF5 without calling MCP or sending a success digest. The optional Mock Notification API is intentionally omitted. Keep the 07:00 schedule disabled during the evidence freeze.

Capture the whole readable branch, the completed MCP/result execution, the Telegram digest and the independent SQL comparison. Do not expose scope tokens in tool parameters. See `evidence/safeguards/34-visible-digest-checks.json` for the local populated and empty-path verification.

## WF5 alert copy in Console

WF5 now visibly follows **Error Trigger Pusat → Susun Pesan Alert → Kirim Alert Tim Ops → Kirim Alert Notification**. After a controlled error, open Console **Mock API → Notification API** to see the same prepared alert under `ops-alerts`. Telegram remains the Ops alert channel. The additional copy uses n8n's existing Mock API credential and has no automatic retry because the simulator's `/notify` endpoint does not deduplicate repeated sends. An API error makes the handler execution fail; inspect it before resending. No fallback delivery if the preceding Telegram node fails is claimed.

For evidence, capture WF5's completed execution and the matching Console notification with business key `LOCAL-WF5-NOTICE`. See `evidence/safeguards/35-wf5-notification-copy.json`.

### Error Trigger sample versus real failure

Clicking Execute on the Error Trigger can supply n8n's built-in `Example Workflow` / `Example Error Message` payload. WF5 now labels that as a sample, removes the sample execution link and does not invent a shop/order ID. Real alerts retain their actual workflow, step, key and execution link; a missing key is explained in plain English. For evidence use a controlled source-workflow error, not the built-in preview. The alert time is when the message is prepared, not a claimed source failure timestamp.
