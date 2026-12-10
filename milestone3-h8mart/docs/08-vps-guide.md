# VPS guide: deployed setup and evidence

Updated 10 December 2026. Owner: Faatihah Rahmah Suwandi. All orders and payments in this milestone are simulated. The latest workflows are deployed and the core production tests passed. Final screenshot and submission review is still in progress.

## Open the services

- n8n: https://h8mart-aien2frs.duckdns.org/
- Protected Console: https://h8mart-aien2frs.duckdns.org/console
- Current EC2 public IP: `54.253.129.196`.
- n8n and task runners: 2.44.7. Timezone: Asia/Jakarta.

The Console username is `h8mart-review`. Read its generated password privately on the VPS from `/home/ubuntu/h8mart-deploy-20261210/console-login-private.txt`. Do not copy that file into the repository, screenshots or chat. Console login is separate from n8n login and from the webhook token.

In Console Settings, use server-side Base URL `http://n8n:5678`, Production mode and header `X-H8Mart-Token` with the matching VPS Header Auth credential. Paths are `h8mart-order-created`, `h8mart-merchant-question`, and `h8mart-compensation`; aliases `delivery-late` and `order-failed` also work. The public assessor endpoints use the HTTPS domain, not Docker hostnames.

Caddy publishes HTTPS. PostgreSQL, Mock API host port and Kuma remain loopback/private; public MCP is blocked. Console alone is intentionally proxied behind Basic Auth. This is an authorised change from the earlier tunnel-only plan.

## What was deployed

The existing private `.env`, database, n8n encryption key and credential IDs were preserved. A private backup was created at `/home/ubuntu/h8mart-private-backups/20261210T090632Z` before changes. It contains the business dump, consistent n8n data, workflow export and configuration. A full restore onto a fresh host has not been tested for this version.

SQL migrations `docs/sql/01-safeguards.sql` through `06-finance-review-state.sql` were applied as the database owner outside n8n. Existing seed data was not reloaded. Ten workflows were imported. WF1–WF5, shared notice delivery and the private merchant receiver were published; manual review helpers remain unpublished. Stock, digest and watchdog schedules are disabled for the marking freeze, while required Production webhooks stay published.

The VPS-specific portable exports are in [workflows/vps](../workflows/vps/README.md). Root workflow exports preserve the local setup. Choose the correct environment; do not import both sets together. Repository files contain placeholders, not live secrets. `docs/deployment/prepare-target.py` maps existing VPS credentials privately; `prepare-vps-finance.py` builds the native Finance variant.

## Telegram: one receiver, two uses

`H8MerchantTelegramChat` owns the bot webhook. The old `H8FinanceCallbacks` receiver is unpublished. Telegram Trigger 1.5 receives private messages and cooperatively forwards native approval callbacks to n8n's approval handler.

Private merchant messages use `ops.telegram_merchants` to select the shop. The test account is registered for M003. Send `/start`, then a question in the private AIEN-FRS bot chat. Finance, Ops and CS groups are notification channels and are not private merchant accounts. Typing another shop ID does not change identity.

Finance uses Send and Wait with **Approve Within Chat**, an approver allowlist and outcome display. The node checks Telegram's actual sender identity; a URL actor parameter is not used as proof. There is no raw resume link in the approval message. Large refunds remain pending until a decision. The existing final amount/eligibility check and serialized payment claim run before Payment.

## Verified production results

| Check | Actual result |
| --- | --- |
| HTTPS and access boundaries | Health 200; missing webhook token and public MCP 403; unauthenticated Console 401 |
| Two stock runs | Runs 321/322: 11/12 shops, 188 refreshed rows each; 205 total/unique saved stock keys |
| Failed merchant | M009 recorded after three attempts; retained stock not confirmed for new orders |
| Orders | Accepted/replayed 200; changed quantity 409; shortage 409; unconfirmed stock 503; invalid event 422 |
| Identity semantics | Client total is recalculated, so changing only total_amount is not an identity conflict; changing quantity is |
| Scoped assistant | M003: 15 orders, 9 cancellations, 8 stock-out cancellations; other-shop request escalated without data access |
| Purchasing request | Confirmed quantities explained, CS ticket created, zero new order/payment changes |
| Private Telegram | M003 welcome and data answer delivered; group/unregistered requests refused |
| Daily digest | Delivered: 162 orders, 25 cancelled/failed, 111/134 on time; scoped MCP cancellation reasons |
| Voucher/automatic refund | Rp10.000 voucher and Rp80.000 refund completed; replay caused zero extra Payment calls |
| Native Finance | User declined APPROVE-labelled fixture and approved DECLINE-labelled fixture; rejected/refunded ledger, approved Rp100.001, RF-00002 |
| Finance replay | Rejected replay 409, refunded replay 200; zero extra Payment calls; three calls total |
| Central WF5 | Deliberate source 1404 failed/HTTP 500; handler 1405 succeeded; Notification 4 and Telegram receipt 535 |
| Cleanup | Three temporary test endpoints 404; no waiting Finance executions; schedules disabled; temporary SSH listener 2222 stopped |

See [closeout progress](../evidence/deploy/CLOSEOUT-PROGRESS.md), [capture tracker](../evidence/VPS-CAPTURE-PROGRESS.md) and [WF5 index](../evidence/wf5/49-vps-evidence-index.md). Do not treat historical/local tests as fresh VPS tests.

## Restart and DNS troubleshooting

Stopping and starting EC2 changed its public IP. Update DuckDNS to the exact current address. Telegram retained the old IP even after DNS was corrected; `docs/deployment/refresh-telegram-ip.py` refreshed the existing webhook IP, preserved its authentication and did not discard queued updates. If the IP changes again, repeat DNS and webhook verification. Keep this instance running during marking.

Direct SSH from the working computer timed out. Deployment used the AWS EC2 Instance Connect browser terminal. Its service prefix-list SSH rule is separate from the administrator IP rule. Temporary port 2222 was only troubleshooting and its listener has been stopped. Remove that temporary inbound rule if it remains; retain necessary administrator/Instance Connect access and HTTPS rules.

Do not independently publish a local Telegram Trigger for this bot; it would take webhook ownership from the VPS. The browser terminal does not provide a normal laptop SSH tunnel.

## Safe operations and rollback

Do not restart/reset Mock API to fix a payment. Its provider history is in memory; a restart loses that history while the database ledger remains. Investigate uncertain outcomes using the existing key, amount and provider reference. Notification retry must not call Payment again.

Keep matching database, n8n data and encryption-key backups. Do not blindly restore an older ledger after a payment may have succeeded. Stop affected entry points and reconcile first. Never use `down -v` as rollback.

## Documentation closeout

Current browser captures include WF5 success, source failure, actual alert context, Notification API receipt, Telegram acceptance receipt, Console notification 4, stock runs, Finance outcomes, CS tickets and M009 retries. Receipts are explicitly labelled; they are not silently presented as actual Telegram chat screenshots.

The actual Ops alert and digest screenshot is now captured and reviewed. Current monitoring proof, complete LLM usage/cost evidence, remaining rubric screenshots and repository/assessor access review are tracked separately. No assessor message has been sent, and no particular score is guaranteed. Dated TCO and ROI assumptions in documents 02–03 remain planning figures, not measured savings or refreshed prices.
