# 01 · Business requirements and process map

Owner: Faatihah Rahmah Suwandi. Updated 10 December 2026. Data and payments are simulated. The latest safeguards have local and current VPS verification; see the separate environment guides.

## Business requirements

| Requirement | Rule and purpose |
| --- | --- |
| Stock reporting | Check 12 shops every 15 minutes during normal operation. Validate each shop's entire report before saving; one failed shop must not stop the others. |
| Stock identity | Save one record per merchant/product key. Current fixture: 205 saved keys; a normal partial run refreshes 188 records from 11 shops. |
| Stock confidence | A saved number is not automatically confirmed. Block a shop after three failed attempts or unusable data; retain old quantities. Never-confirmed shops start blocked. A valid partial report confirms included products only. |
| Order intake | Validate inputs, check confirmation and quantity, and save once per order ID. Return 422 invalid, 503 unconfirmed, 409 shortage/conflicting repeat, or 200 accepted. Equivalent accepted repeats return their saved result. |
| Recovery | Existing schedule or manual sync can recover a shop. Alert Ops when blocked and when recovered. A schedule intentionally stopped does not age-expire confirmed shops; warn Ops separately. |
| Customer reminder | Trusted private test customer can receive an automatic stock-recovery reminder after a blocked attempt. It lasts 24 hours from the original request and requires all requested quantities to be confirmed and sufficient. |
| Merchant assistance | Read own-shop KPI, cancellation and stock facts through scoped MCP tools. Explain in plain language. Escalate uncertainty and every purchasing request to CS; do not create chat orders. |
| Compensation | Apply documented voucher tiers. Refund only eligible failed/captured orders using the stored amount. Refunds above Rp100,000 require Finance. Recheck before payment; stop unexpected amount mismatches. |
| Reliability | Stable payment keys, atomic claims, dead-letter records, safe alerts and success heartbeat. Uncertain payment or notification delivery needs review before resending. |
| Assessment freeze | After collecting evidence, disable repeated schedules while keeping required webhooks published. |

Stakeholders: customers, shops, couriers, Ops, Finance, CS and the instance owner. The seed has 162 orders on its latest data day. Monthly workload and wage figures in document 02 are planning assumptions.

Scope: WF1–WF5, supporting n8n workflows, existing PostgreSQL, MCP, simulated APIs, Telegram and monitoring. Excluded: real payments, automatic chat purchasing, stock reservation/decrement, merchant inventory reconciliation, price changes, sales prediction and high availability.

## Business problems and sources

| Business problem | Source in the supplied case | Response in this solution |
| --- | --- | --- |
| Stock updates fail or arrive late, so customers may order unavailable products | [Case scenario, problem 1](../README.md#1-skenario); [WF1 scenario](../guide/wf1-stock-sync-order-intake.md#skenario): M004 transient failure, M007 slow, M009 permanent failure | Per-shop retry, atomic confirmation/save, failure recording and confirmed-stock gate |
| Delay compensation is manual and failed-order refunds can be duplicated | [Case scenario, problems 2–3](../README.md#1-skenario); [WF4 guide](../guide/wf4-compensation-refund.md) | Deterministic policy, Finance decision, stable payment identity and final checks |
| CS manually retrieves merchant facts | [Case scenario, problem 4](../README.md#1-skenario); [WF3 guide](../guide/wf3-ai-merchant-assistant.md) | Scoped read-only MCP tools, structured AI answer and human CS handoff |
| Stopped stock sync or daily reports can go unnoticed | [Case scenario, problem 5](../README.md#1-skenario); [WF5 guide](../guide/wf5-reliability-monitoring.md) | Central error alerts, heartbeat, silent-failure checks and duration warning |

## Before automation

```mermaid
flowchart TD
 A[New order or stock report] --> B[Ops asks shop and copies stock]
 B --> C{Stock known and enough?}
 C -->|Yes| D[Process order and monitor courier]
 C -->|No| E[Contact shop and customer]
 D --> F{Delay or failed order?}
 F -->|Yes| G[Calculate compensation and ask Finance]
 G --> H[Pay and copy payment reference]
 F -->|No| I[Prepare report and answer merchant manually]
 H --> I
 E --> I
```

## Proposed process and current local implementation

```mermaid
flowchart TD
 S[Schedule or manual stock run] --> V[Fetch with retry and validate whole shop report]
 V -->|Valid| SAVE[Atomically save quantities and confirmation]
 V -->|Invalid or all attempts fail| BLOCK[Keep old values and block shop; record failure]
 SAVE --> RUN[Record summary; Merge catalogue for reporting]
 RUN --> HB[Heartbeat only when usable sync succeeds]
 O[Order webhook] --> VALID{Valid request and replay identity?}
 VALID -->|New valid request| CONF{All requested stock confirmed?}
 CONF -->|No| R503[503; eligible test-customer reminder]
 CONF -->|Yes| Q{Enough quantity?}
 Q -->|Yes| ACCEPT[Save one order; 200]
 Q -->|No| R409[409 shortage]
 E[Delay or failed order] --> POLICY[Check policy and stored amount]
 POLICY -->|Large refund| FIN[Finance decision]
 FIN -->|Decline| REJECT[Record rejected; no payment]
 FIN -->|Approve| CHECK[Recheck eligibility and amount; claim once]
 POLICY -->|Voucher or small refund| CHECK
 CHECK --> PAY[Mock Payment with stable key]
 PAY --> RESULT[Persist result; readable notification and HTTP response]
 M[Merchant question] --> TOOLS[Scoped MCP tools]
 TOOLS --> AI[AI explains verified merchant data]
 AI --> GUARD[Validate answer and access]
 GUARD --> ANSWER[Readable facts or CS ticket]
 D[Daily digest] --> KPI[SQL KPI and scoped MCP cancellation reasons]
 KPI --> OPS[Readable Ops digest]
```

## How the steps map to n8n

| Step | Node/workflow | Simple explanation |
| --- | --- | --- |
| Stock fetch | WF1 HTTP Request and merchant loop | Try each shop without losing other shops' results. |
| Validate and save | WF1 Validate and Save Merchant Stock → `ops.apply_shop` | Reject unusable reports and save valid shop data atomically. |
| Catalogue Merge | WF1 Merge | Add product IDs and readable names for stock-out reporting. |
| Run summary | WF1 Upsert Stok dan Catat Sync Run | Despite its older name, this now records the aggregate run; per-shop stock is already saved upstream. |
| Order intake | WF1 PostgreSQL and response nodes | Check identity, confirmation and quantity, then return a business result. |
| Digest | WF1 SQL and MCP Client → WF2 | Count orders and fetch cancellation reasons from verified data. |
| Merchant answer | WF3 Agent, WF2 tools, parser and guardrail | AI explains facts; rules enforce access and CS handoff. |
| Finance/payment | WF4 decision, final checks and payment claim | A human approves large refunds; a database check protects the final action. |
| Failure handling | WF5 Error Trigger and safe message | Tell Ops what failed and where to investigate without leaking credentials. |

## Human decisions and remaining boundaries

Finance decides large refunds; Ops investigates uncertain outcomes and recovery; CS handles purchasing requests and questions the assistant cannot safely answer. Local Finance uses signed browser links. The VPS uses verified native Telegram buttons with an approver allowlist. Private merchant messages remain disabled locally and have been verified on the HTTPS VPS.

These safeguards extend the original case, including HTTP 503 and supporting tables. They are documented participant choices, not claimed coach approval. See [local guide](07-local-guide.md), [VPS guide](08-vps-guide.md) and [readiness](04-readiness-checklist.md).
