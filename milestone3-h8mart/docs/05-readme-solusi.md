# H8Mart Quick-Commerce Ops · Faatihah Rahmah Suwandi

Updated 10 December 2026. Five main n8n workflows synchronise shop stock, receive orders, explain merchant data, handle simulated compensation and alert Ops. Supporting workflows handle notices, reviewed recovery and the verified VPS Telegram adapter.

**The latest safeguards have passed local and current VPS core tests.** Older VPS evidence remains labelled historical; see the current VPS guide and capture tracker.

## Start here

- [Local guide](07-local-guide.md): existing laptop services, Console settings, node explanations, test steps and troubleshooting.
- [VPS guide](08-vps-guide.md): deployed setup, HTTPS, native Telegram integration, verified results and rollback.
- [Readiness and remaining evidence](04-readiness-checklist.md).
- [Detailed safeguards](06-safeguards.md) and [test evidence index](../evidence/safeguards/README.md).

## Business and presentation documents

[BRD and coded maps](01-brd-process-map.md), [PRD](12-prd-milestone.md), [provisional rubric review](13-rubric-review.md) and [presentation/demo guide](../presentation/README.md) explain why each business step maps to its implementation.

## Architecture

```mermaid
flowchart LR
 Console[Console or authenticated webhook] --> N8N[WF1 stock and orders / WF3 assistant / WF4 compensation]
 Manual[Manual runs; schedules currently disabled] --> N8N
 N8N --> PG[(PostgreSQL core and ops)]
 N8N --> Mock[Simulated Stock / Payment / Notification]
 N8N --> MCP[WF2 scoped read-only tools]
 MCP --> PG
 N8N --> AI[AI language and structured output]
 N8N --> TG[Outbound Ops / Finance / CS Telegram]
 Finance[Finance: local signed Wait or VPS native buttons] --> N8N
 N8N --> Kuma[Success heartbeat]
 N8N -. failure .-> WF5[WF5 safe alert]
 Receiver[Verified single HTTPS Telegram receiver] --> N8N
```

## Workflow files

Root `workflows/` exports target the local setup. For current VPS native Finance and merchant ingress, use the complete `workflows/vps/` set instead. Select target credentials after import; placeholder IDs are intentional. Do not import both sets into the same IDs.

| File | Purpose and current boundary |
| --- | --- |
| wf1-stock-sync-order-intake.json | Validate/save stock, confirmed-stock order gate, daily SQL + MCP digest and monitoring. Three schedules disabled locally; webhook published. |
| wf2-merchant-data-tools.json | Scoped read-only KPI, cancellation and stock tools. |
| wf3-ai-merchant-assistant.json | Readable own-shop answers, structured validation and CS tickets. Every purchasing request goes to CS after a factual stock explanation. |
| wf4-compensation-refund.json | Voucher tiers, refund eligibility, local Finance Wait, final checks, payment claims and business HTTP results. |
| wf5-reliability-monitoring.json | Safe central failure alerts with workflow, node, time and business key. |
| wf1b-stock-notice-delivery.json | Shared delivery of eligible test-customer recovery notices. |
| wf1c-manual-notice-review.json | Manual review of uncertain notice delivery; not an automatic resend. |
| wf3b-telegram-merchant-chat.json | Private-chat adapter; simulated locally and real HTTPS ingress verified on VPS. |
| wf4b-payment-reconciliation.json | Manual reviewed payment reconciliation using original identity/key. |
| wf4c-notification-retry.json | Notification-only retry; no Payment call. |
| wf4b-finance-callbacks.json | Historical receiver; unpublished on VPS. Native Finance callbacks share the current merchant receiver. |

## Local quick check

Open n8n at `http://localhost:5678` and Console at `http://localhost:8080/console`. The existing n8n container is `phase3-n8n-1`; its local database host is `h8mart-ops-postgres-1:5432`.

From the repository directory, these read-only checks work in Bash and PowerShell 7:

```bash
docker ps -a --format 'table {{.Names}}	{{.Status}}	{{.Ports}}'
docker compose -f compose.yaml -f reuse-n8n.yaml config --quiet
```

Do not start the default full local stack: it would create another n8n. The [local guide](07-local-guide.md) lists the supporting-service start command and exact Console paths. Store the private value of `WEBHOOK_TOKEN` in Console Settings under `X-H8Mart-Token`; it is not an OpenAI key.

## Expected behaviour

| Scenario | Expected result |
| --- | --- |
| Current stock fixture | 11/12 shops, 188 refreshed records, 205 unique saved keys. M009 intentionally fails and stays blocked. |
| Invalid / insufficient / unconfirmed new order | 422 / 409 / 503; no accepted order. |
| Equivalent accepted replay | Saved response, `replayed: true`; no second order. Changed request with same ID conflicts. |
| Merchant KPI question | Verified own-shop facts. “Yesterday” uses the latest dataset day, currently 2 December 2026. |
| Purchasing question | Friendly stock explanation and CS ticket; no order/reservation/payment. |
| Delay voucher | Rp10,000 / Rp20,000 / Rp30,000 for positive delays up to 15 / up to 30 / above 30 minutes. |
| Eligible failed/captured refund | Stored order amount; up to Rp100,000 automatic, above that pending Finance. |
| Payment uncertainty or amount mismatch | Stop and investigate. A repeated event must not force a second payment. |

Local Finance uses labelled signed links, not native Telegram callback buttons. Real incoming private chat and native Finance approval are verified on the VPS; use the portable variants in workflows/vps. Only one receiver may own the bot webhook; do not independently publish both Telegram receivers.

## Evidence and limitations

See [screenshot checklist](../evidence/SCREENSHOT-CHECKLIST.md). Latest local records include actual scoped AI/MCP cases, Finance lifecycle/replay, invalid-decision waiting, digest/SQL agreement, stock uniqueness and no-order purchase handoff. Draft screenshots still need wider captures and visual secret review.

No real payments, inventory reservation, price changes, automatic chat ordering or high availability are implemented. The mock payment API loses idempotency memory on restart; the database ledger does not. Do not restart/reset it as a recovery shortcut.

Complete token billing measurements, remaining participant screenshots/monitoring proof and assessor access review remain pending. Current VPS HTTPS and real Telegram ingress/buttons passed. Historical prices and ROI in documents 02–03 are dated planning assumptions, not measured savings or current quotations.

## Repository map

| Location | Contents |
| --- | --- |
| docs/01–05 | Required business, design/ROI, TCO, readiness and solution documents |
| docs/06–08 | Detailed safeguards and separate local/VPS guides |
| docs/sql | Supporting migrations 01–06 |
| workflows | Portable exports with credential placeholders |
| evidence | Participant results; local and historical VPS evidence are labelled separately |
| fixtures, seed, mock-api | Provided synthetic test inputs and simulated services |
| guide, SETUP.md | Original milestone requirements and starter instructions |

The supplied case documents remain reference material. Participant implementation status is described here and in document 04; an instructor screenshot is not participant evidence.

## Authenticated local verification commands

These commands use the existing local published order endpoint. Run from the repository directory with Bash or PowerShell 7. Enter the private webhook token when prompted; do not paste it into documentation or enable shell tracing/transcripts. The fixed fixture may return a saved replay. Use the Console's new-order-ID action for a fresh decision. These commands can create a synthetic order if the fixture has not already been accepted; they do not call Payment.

Bash (Linux/macOS/Git Bash):

```bash
read -r -s -p 'X-H8Mart-Token: ' H8_VERIFY_TOKEN
curl -i --request POST 'http://localhost:5678/webhook/h8mart-order-created' --header "X-H8Mart-Token: $H8_VERIFY_TOKEN" --header 'Content-Type: application/json' --data-binary @fixtures/event-order-created-ok.json
unset H8_VERIFY_TOKEN
```

PowerShell 7:

```powershell
$h8Secret = Read-Host 'X-H8Mart-Token' -AsSecureString
$h8VerifyToken = [System.Net.NetworkCredential]::new('', $h8Secret).Password
Invoke-WebRequest -Method Post -Uri 'http://localhost:5678/webhook/h8mart-order-created' -Headers @{'X-H8Mart-Token'=$h8VerifyToken} -ContentType 'application/json' -InFile 'fixtures/event-order-created-ok.json' -SkipHttpErrorCheck
Remove-Variable h8VerifyToken, h8Secret
```

For a read-only connectivity check before sending a fixture, run `curl -i http://localhost:5678/healthz` in Bash or `Invoke-WebRequest http://localhost:5678/healthz` in PowerShell. A health response does not prove business rules; compare the event response and saved results with the [local guide](07-local-guide.md). Public HTTPS verification remains deferred.

The [requirement-to-evidence map](09-requirement-evidence-map.md) identifies verified local results, required screenshots and remaining submission work.
