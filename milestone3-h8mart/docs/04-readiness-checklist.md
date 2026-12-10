# Governance and readiness checklist

Owner: Faatihah Rahmah Suwandi. Updated 10 December 2026 after VPS audit at 17:18 WIB. Core prototype checks passed. This checklist records the actual environment and remaining limits, not a production certification.

## Current VPS readiness

| Check | Status | Evidence |
| --- | --- | --- |
| Required workflows published | Passed, WF1–WF5, current chat and notice child active | [Audit 37](../evidence/deploy/37-vps-monitoring-usage-audit.json), [VPS exports](../workflows/vps/) |
| Error Workflow links | Passed WF1–WF4 reference WF5 | Audit 37 |
| Public HTTPS and production boundaries | Health 200, Console unauthenticated 401, public MCP/missing-token calls blocked 403 | Deployment record 34 and [VPS guide](08-vps-guide.md) |
| Stock and identity | Two runs 321/322, 205 total/unique keys, 11/12 shops and 188 refreshed each | [Initial tests](../evidence/deploy/22-vps-stock-sync-results.json), [stock view](../evidence/wf1/80-vps-console-sync-321-322.jpg) |
| Orders | Accepted/shortage/unconfirmed/invalid/replay and quantity identity conflict passed | [Closeout](../evidence/deploy/CLOSEOUT-PROGRESS.md), records 23/30/33 |
| MCP and database scope | Actual tool calls, trusted merchant scope, reader INSERT privilege false | Closeout and [safeguards](../evidence/safeguards/README.md) |
| Real private Telegram | Passed for registered M003, foreign group refused, cross-shop escalated | VPS closeout and participant private-chat records |
| Native Finance identity | Passed sendAndWait, allowed sender, actual approve/decline, no waiting executions | [Finance outcomes](../evidence/wf4/50-vps-console-refund-outcomes.jpg), audit 37 |
| Payment repeat safety | Voucher/auto-refund/rejected/approved outcomes, replay adds no calls, final provider calls 3 | [Payment test record](../evidence/deploy/24-vps-payment-and-finance-tests.json), closeout |
| Central WF5 | Passed controlled source 1404 error, handler 1405 success, Notification 4 | [WF5 index](../evidence/wf5/49-vps-evidence-index.md), [Ops chat](../evidence/wf5/52-vps-ops-chat-alert.png) |
| Monitoring | Persisted Up/Down verified; latest Down expected after intentional schedule freeze | [Monitoring audit notes](../evidence/wf5/54-vps-monitoring-audit.md). This is not a fresh complete UI cycle. |
| Schedules and cleanup | Three schedules disabled, required webhooks remain published, temporary endpoints gone, temporary 2222 listener stopped | Closeout records 33–34. Remove leftover inbound 2222 rule if present. |
| Secret and export review | Reviewed exports use placeholders. Private env/password/token/backup excluded | [Publication verification](../evidence/deploy/40-publication-verification.json). Further screenshots still require visual review. |
| Repository | Public main contains milestone3-h8mart, verified push | [Public folder](https://github.com/faatihahrs/AIEN-RMT002-FaatihahRahmahSuwandi/tree/main/milestone3-h8mart) |
| Instructor access DM | Participant action, not claimed sent | [Private-message template](11-assessor-message-template.md). Never commit assessment token. |

## Failure response and ownership

| Dependency | Current behaviour / accountable owner |
| --- | --- |
| Merchant Stock API | Three attempts, per-shop validation, keep old values and block unusable merchant, dead-letter, continue other shops. Ops. |
| Mock Payment | Atomic claim and stable key. Investigate uncertain result before reconciliation. Never restart mock or clear ledger to force retry. Ops/Finance. |
| Notification/Telegram | Payment and delivery status are separate. Uncertain delivery requires review; notification-only retry contains no payment. Ops/CS. |
| PostgreSQL | Healthcheck and persistent volume. Runtime owner-migration privileges separate from reader/writer. Instance owner. |
| LLM | Parser and scoped tools with guardrails/CS fallback. Confidence is not calibrated correctness. CS and credential owner. |
| Incoming Telegram | One HTTPS receiver routes merchant messages and Finance callbacks, old receiver unpublished. Instance owner. |
| VPS/DNS | Update public IP/DuckDNS and verify Telegram cached target after EC2 restart. Keep available during assessment. Instance owner. |

## Limits and unfinished evidence

| Item | Status |
| --- | --- |
| Full model billing | Only prompt token estimates found, completion counts and total invoice cost unverified. [Usage review](../evidence/deploy/39-model-usage-review.md). |
| Complete screenshots | Twelve reviewed VPS captures include WF5, Console, actual Ops chat and business views. Some ideal WF1–WF4 executed canvas/list and monitoring UI captures remain partial. [Tracker](../evidence/VPS-CAPTURE-PROGRESS.md). |
| Backup/restore | Pre-change private backup, historical PostgreSQL restore and SQLite integrity evidence. Full restore to new host and automatic daily job not claimed. |
| Business validation | Baseline manual process and ROI assumptions need stakeholder playback. [BRD section 7](01-brd-process-map.md#7-catatan-validasi-stakeholder). |
| Real commerce | Simulated payments, no chat checkout, stock reservation/decrement, HA or real settlement reconciliation. |

## Local evidence and environment differences

[Local guide](07-local-guide.md), [safeguard index](../evidence/safeguards/README.md) and [local canvas gallery](../evidence/LOCAL-CANVAS-GALLERY.md) retain detailed local tests. Local Finance uses signed browser Wait links. VPS uses native Telegram approval identity. Local design screenshots do not prove that native VPS ingress happened; current VPS tests are separately indexed. Use root local exports or the complete VPS export set, never mix both blindly.

No score, uninterrupted availability or completion of instructor smoke tests is guaranteed. The [PRD](12-prd-milestone.md) and [provisional rubric review](13-rubric-review.md) preserve these distinctions.
