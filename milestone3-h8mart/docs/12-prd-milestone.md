# PRD · H8Mart operations automation

Owner: Faatihah Rahmah Suwandi. Version 1.0, 10 December 2026. Status: implemented milestone prototype, core VPS checks passed, business stakeholder validation pending.

## Product purpose and sources

Provide explicit stock/order decisions, merchant answers from scoped facts, accountable compensation and visible failures for the fictional H8Mart case. The [BRD and process translation](01-brd-process-map.md) explains the problem and decision owners. This PRD describes user behaviour and acceptance criteria. It supplements the milestone BRD, without inventing a new graded requirement.

The [P3W3D3 guide](https://github.com/H8-AIEN/hol_phase3_week3_day3/) provides the mapping method. H8Mart [case](../README.md#1-skenario), [tasks](../guide/tasks.md) and [submission guide](../guide/submission.md) determine this product's requirements. No stakeholder interview or business sign-off is claimed.

## Users and journeys

| User | Trigger and need | Result |
| --- | --- | --- |
| Customer application | Send order.created | Accepted 200, shortage/conflict 409, unconfirmed 503, invalid 422. Equivalent repeats return saved outcome. |
| Ops | Periodic stock run or failing process | Per-shop sync summary, retry/dead-letter, business-key alert and digest. |
| Merchant | Ask own-shop question in private bot or authenticated Console | Grounded answer, or safe stock help and CS ticket. |
| Finance | Review large eligible refund | Authenticated Approve/Decline, final checks, persisted outcome. |
| CS | Receive escalation | Ticket and reason with no promise of unapproved purchase/refund. |

## Scope and functional acceptance criteria

| ID / process | User story / requirement | Given / when / then acceptance | Current evidence |
| --- | --- | --- | --- |
| FR01 S0–S3 | Ops keeps stock usable despite one merchant failure | Given 12 fixtures, when two syncs run, then 205 unique keys remain, product mapping exists and other merchants continue after failure. | VPS runs 321/322, 11/12 shops, 188 refreshed each. [initial tests](../evidence/deploy/22-vps-stock-sync-results.json). |
| FR02 O0–O3 | Customer receives a correct order result | Given valid identity and confirmed sufficient stock, then 200 and one order. Shortage 409, unconfirmed 503, invalid 422. Changed quantity with same ID 409. | [VPS closeout](../evidence/deploy/CLOSEOUT-PROGRESS.md), records 23/30/33. |
| FR03 R1 | Ops reads a dated daily digest | When non-empty latest data day is selected, then SQL KPI and scoped MCP reasons agree and Telegram receives the report. | 162 orders, 25 cancelled/failed, 111/134 on-time, data day 2026-12-02. [Ops capture](../evidence/wf5/52-vps-ops-chat-alert.png). |
| FR04 A0–A3/A5 | Merchant understands own-shop performance | Given registered private M003 chat, when asking cancellation question, then report 15 orders, 9 cancelled/failed, 8 stock-out and 1 customer cancellation. | Actual private conversation and VPS AI checks in closeout. |
| FR05 A3–A5 | Unsupported or unsafe request reaches CS | When cross-shop request, low confidence or purchase request occurs, then create ticket and CS notification. No automatic purchase/payment. | VPS CS tickets 7–10, order/payment delta 0. [CS view](../evidence/wf3/50-vps-console-cs-tickets.jpg). |
| FR06 F0–F2/F4–F5 | Eligible delay receives one voucher | Given positive delay and existing eligible order, then tiered voucher, saved reference and replay with zero extra provider calls. | Rp10,000 VC-00001 and replay delta 0. |
| FR07 F2–F5 | Finance controls large refunds | Given failed/captured order >Rp100,000, then 202 pending with no payment until allowed human approves. Decline records rejected without payment. | Both actual decisions passed. Label APPROVE was declined, label DECLINE was approved for Rp100,001 RF-00002. [outcomes](../evidence/wf4/50-vps-console-refund-outcomes.jpg). |
| FR08 E1 | Ops receives actionable errors | When controlled source fails, then WF5 succeeds and sends workflow/step/time/business key/execution link to Ops and Notification API. | Source 1404 error, handler 1405 success, notification 4. [WF5 index](../evidence/wf5/49-vps-evidence-index.md). |
| FR09 E1 | Ops detects failure without an exception | Zero usable rows, empty digest, slow run or missing heartbeat produce explicit failure/warning evidence. | Local/historical path tests and current Kuma history. [monitoring notes](../evidence/wf5/54-vps-monitoring-audit.md). Fresh UI coverage remains partial. |

## Non-functional requirements

| ID | Requirement | Acceptance / limitation |
| --- | --- | --- |
| NFR01 | Deterministic business actions | SQL identity/claim checks plus stable Payment Idempotency-Key. No second provider call on tested repeats. Resetting mock provider is outside this guarantee. |
| NFR02 | Access separation | Header Auth for production webhooks, internal MCP and separate database reader/writer roles. Foreign merchant requests denied/escalated. Console Basic Auth. |
| NFR03 | Secret handling | Credentials in ignored env/n8n only. Public exports placeholders. Private assessor message kept outside repo. |
| NFR04 | Time and observability | Asia/Jakarta workflow setting, 15-minute stock / 07.00 digest configured, run_id and business keys in evidence. Schedules intentionally disabled for marking. |
| NFR05 | Availability | HTTPS VPS and persistent volumes. Single host only. No HA or continuous uptime SLA. |
| NFR06 | Performance | Duration threshold warning exists. Observed stock runs 6.765s and 6.576s are fixture observations, not load-test SLA. |
| NFR07 | AI behaviour | Read-only merchant tools, structured parser, access/rule checks and CS fallback. Confidence is a routing signal, not a calibrated accuracy guarantee. |

## Business decision ownership

Rules own stock comparisons, voucher tiers, stored payment amounts and replay logic. AI owns wording of fact-based merchant explanations. Finance owns large-refund decisions, CS owns unresolved/purchase follow-up, Ops owns uncertain outcomes and incident investigation. See BRD F3/A4/E1 for visible handoff nodes.

## Success metrics

Engineering acceptance: no duplicate stock/order key in tested fixtures, zero extra payment calls on tested repeats, scoped data, explicit error statuses and delivered controlled alert. Measured fixture facts are recorded, not projected to all traffic.

Business hypotheses: save 42.33 labour hours/month, planning net benefit Rp2,382,118/month, planning payback 0.38 month. These reuse dated assumptions in [ROI](02-desain-solusi-roi.md), not measured savings or current provider quotes. Track actual case volumes, handling time, escalation rate and complete provider usage before evaluating realised ROI.

## Dependencies, release and open decisions

PostgreSQL, private Mock APIs, n8n/runners, Caddy/DuckDNS, Telegram, existing LLM credential and Kuma. One Telegram receiver routes messages and Finance callbacks. Old same-bot receiver and controlled error source remain unpublished. Temporary verification endpoints removed. Payments remain simulated.

Core VPS tests and clean publication passed. Keep required workflows published and instance alive through marking. Never rerun payments just for screenshots. Missing complete billing, some ideal execution/monitoring images, business sign-off, full-host restore and instructor private access DM remain explicit limitations/actions. See [readiness](04-readiness-checklist.md).

## Change policy

Documentation updates do not alter runtime rules. Changes to thresholds, merchant identity, stock expiry, payment semantics or automatic ordering require a new requirement decision, tests and release review. Demo uses saved receipts whenever a new action would affect payment state.
