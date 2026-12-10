# Milestone requirement-to-evidence map


## Verified VPS status — 10 December 2026, 17:03 WIB

WF5 passed: controlled source execution **1404** returned 500; central handler **1405** succeeded; Mock Notification **4** contains `VPS-WF5-CLOSE-20261210`. Payment calls stayed at three. The changed-quantity order conflict returned 409. All three temporary verification endpoints now return 404, schedules remain disabled, and no Finance execution is waiting. The temporary SSH listener on 2222 was stopped. HTTPS health is 200, Console requires authentication (401), and public MCP/missing-token production requests are blocked (403). Current external checks are in deployment evidence 34. Final readable screenshots, monitoring evidence, usage/submission review remain separate closeout items; no guaranteed score or completed assessor submission is claimed.

Owner: Faatihah Rahmah Suwandi. Review date: 10 December 2026. This is a local documentation audit against the supplied [tasks](../guide/tasks.md) and [submission evidence table](../guide/submission.md#evidence). It is not a score prediction or a claim that submission is complete.

## Seven assessment areas

| Area | Required documentation / implementation | Current evidence and remaining work |
| --- | --- | --- |
| Business requirements and solution design (15) | At least three sourced problems; different as-is/to-be maps; human and AI decisions; translation to n8n; five approach decisions; ROI formulas and risks | [01](01-brd-process-map.md) includes sourced problems, process maps and node mapping. [02](02-desain-solusi-roi.md) includes five approach decisions and dated ROI assumptions. Full actual LLM token-cost measurement remains incomplete. |
| n8n workflow build (20) | Appropriate triggers, normalisation, catalogue Merge, idempotent upsert, order IF/Switch, explicit Asia/Jakarta timezone and published workflows | Current portable exports include visible stock/order/digest checks. Local WF1–WF5 use Asia/Jakarta; WF1–WF4 reference WF5. Final readable canvas/Executions screenshots remain partly incomplete; actual Telegram Trigger execution remains HTTPS-dependent. |
| System integration and MCP (15) | Database roles, authenticated APIs/webhooks, Payment idempotency key, Notification API, three Telegram groups and scoped read-only tools | Existing local tests cover APIs, actual agent MCP, digest MCP, reader restrictions and Ops/CS/Finance flows. See evidence indexes below. Current native Telegram Finance identity/buttons and live merchant ingress still need the future HTTPS session. |
| AI on automation (10) | Structured answer, guardrails, CS escalation, fallback and dev-set/injection evidence | Actual AI tests and controlled fallback are indexed under WF3. Final answer, ticket and CS-message screenshots are pending review. Ten dev-set cases are a fixed evaluation, not a general accuracy claim. |
| Reliability and monitoring (15) | Retry, dead-letter, Telegram alerts, central Error Workflow, Kuma Up/Down, a silent-failure check and duration warning | Local and historical evidence exists. Both silent-failure paths tested. WF5 execution 723 screenshot accepted; Console/Telegram images need recapture as recorded in its note. Separate readable retry/dead-letter/Kuma/slow proof still needs final review. |
| Deployment, cost and governance (15) | Current VPS HTTPS, public smoke test, three-option 12-month TCO with dated sources, access controls, secret-safe exports and evidence | [03](03-tco-deployment.md) contains dated cost formulas and historical deployment information; [04](04-readiness-checklist.md) states limits. No new VPS work is authorised. Current HTTPS and deployment proof remain pending. Screenshot privacy review is incomplete. |
| Workflow quality and documentation (10) | Descriptive nodes, explanatory notes, solution diagram, setup and verification instructions, numbered evidence | [05](05-readme-solusi.md) links the local/VPS guides and provides Bash and PowerShell verification commands. Numbered workflow evidence indexes are available. Screenshots remain an explicit closeout task. |

Point allocation follows the supplied root README. Scores are assigned by the assessor, using repository evidence and the Production URL smoke test.

## Evidence folder entry points

| Folder | Participant evidence index |
| --- | --- |
| WF1 | [Stock, orders and digest](../evidence/wf1/39-local-evidence-index.md) |
| WF2 | [Merchant tools and MCP](../evidence/wf2/39-local-evidence-index.md) |
| WF3 | [Assistant and CS](../evidence/wf3/39-local-evidence-index.md) |
| WF4 | [Compensation and Finance](../evidence/wf4/39-local-evidence-index.md) |
| WF5 | [Alerts and monitoring](../evidence/wf5/39-local-evidence-index.md) |
| Latest machine-readable results | [Safeguards index](../evidence/safeguards/README.md) |
| Screenshots | [Capture progress](../evidence/LOCAL-CAPTURE-PROGRESS.md) and [checklist](../evidence/SCREENSHOT-CHECKLIST.md) |

## Items that cannot be completed by filling text

1. Replace the partial Console notification image and privacy-unclean Telegram image. Do not publish the current Telegram original with its unrelated sidebar/user-ID preview.
2. Complete readable canvas and Executions captures for all five workflows, plus the required business-result images. Instructor assets and narrow drafts do not replace them.
3. Review actual retry/request-count, new-stock-out, dead-letter for M009 and HM-SP-099, slow warning and Kuma Up/Down evidence. Do not call old monitoring results a fresh cycle.
4. Obtain complete actual LLM execution usage before claiming the token-cost criterion. Current tokenUsageEstimate with zero completion tokens is insufficient. Keep the ROI budget labelled as estimated until then.
5. After separate VPS authorisation, migrate the reviewed version, verify public HTTPS and required Production URLs, and collect new deployment evidence. Historical results are not current availability proof.
6. Finish real incoming merchant Telegram and verified native Finance callback integration with one bot receiver. The submission guide permits local Wait evidence as an approval alternative; do not describe signed-link tests as native Telegram identity proof.
7. Finalise the public repository, last push and private assessor access message only after secret and screenshot review. No repository remote, DM delivery or final push is claimed as done.

## Preserved business and assessment boundaries

Payments are simulated. Purchasing requests receive confirmed-stock help plus a CS ticket, not an automatic order. Stock reservation/decrement is out of scope. Saved stock and confirmed availability are distinct. Equivalent accepted replays return the original response. Final eligibility/amount checks remain atomic with payment claims. An uncertain payment must be investigated before resending.

Schedules remain paused locally while required webhooks remain published. Do not enable a localhost Telegram Trigger or perform VPS work to complete documentation. After future VPS evidence and initial stock sync, follow the supplied submission schedule freeze and keep the target available during assessment.

## VPS verification update — 10 December 2026

See [VPS closeout progress](../evidence/deploy/CLOSEOUT-PROGRESS.md) and deployment records 16–30 for current results. Stock sync, invalid inputs, private merchant conversation, scoped cancellation facts, delivered digest, native Finance approve/decline and payment replay protection have current VPS evidence. The latest closeout also confirms shortage 409, unconfirmed stock 503, one order after equivalent replay, other-merchant escalation, purchase-to-CS with zero order/payment changes and reader INSERT privilege false. Changing only client total_amount returns the saved replay because totals are server-derived; the conflict test must change quantity or other actual order identity. Controlled WF5 verification, temporary-hook removal and final screenshot review remain pending until their actual outputs are recorded. No guaranteed score or completed assessor submission is claimed.

Current browser capture progress: [VPS capture tracker](../evidence/VPS-CAPTURE-PROGRESS.md) and [WF5 VPS evidence](../evidence/wf5/49-vps-evidence-index.md). Five genuine VPS UI captures are saved and reviewed. Console and actual Telegram-chat captures remain pending; API receipts are explicitly distinguished from those views.
