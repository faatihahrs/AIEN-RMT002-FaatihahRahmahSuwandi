# VPS closeout — 10 December 2026


## Verified VPS status — 10 December 2026, 17:03 WIB

WF5 passed: controlled source execution **1404** returned 500; central handler **1405** succeeded; Mock Notification **4** contains `VPS-WF5-CLOSE-20261210`. Payment calls stayed at three. The changed-quantity order conflict returned 409. All three temporary verification endpoints now return 404, schedules remain disabled, and no Finance execution is waiting. The temporary SSH listener on 2222 was stopped. HTTPS health is 200, Console requires authentication (401), and public MCP/missing-token production requests are blocked (403). Current external checks are in deployment evidence 34. Final readable screenshots, monitoring evidence, usage/submission review remain separate closeout items; no guaranteed score or completed assessor submission is claimed.

Target: `54.253.129.196`, n8n 2.44.7, HTTPS `h8mart-aien2frs.duckdns.org`.

## Verified

- Private pre-deployment backup created; full restore not yet tested.
- SQL migrations 01–06 applied; ten workflows imported, seven required workflows published. Schedules disabled.
- HTTPS health 200; public MCP and missing-token production requests 403.
- Console intentionally exposed behind generated Basic Auth; unauthenticated request 401. Login remains only on VPS.
- Two stock runs: 11/12 shops, 188 rows refreshed each; 205 total and unique stock keys.
- Invalid order, merchant, delivery and failure requests: 422.
- HTTP and private Telegram M003 answer: 15 orders, 9 cancellations, 8 stock-out cancellations.
- Private-chat registration succeeds; groups/unregistered chats correctly refused. Unsupported broad question escalated to CS ticket 7.
- Daily digest delivered: 162 orders, 25 cancellations, 111/134 on-time deliveries, verified scoped MCP reasons.
- Fresh voucher Rp10.000 and automatic refund Rp80.000; equivalent replays made no additional provider calls.
- Native Finance buttons: user declined APPROVE-labelled fixture and approved DECLINE-labelled fixture. Ledger rejected/refunded, approved amount Rp100.001 and reference RF-00002. Three total provider calls.
- Telegram cached old IP repaired without discarding pending updates; native callback delivery confirmed.

## Earlier closeout checklist — now superseded by records 30–40

- New order accept/replay/conflict/shortage/unconfirmed cases; purchase-to-CS and cross-merchant guard; final Finance replays.
- Controlled current WF5 error and notification; reliability/monitoring proof for this VPS version.
- Readable current VPS execution and chat-only screenshots; original user screenshots include unrelated sidebars and are not automatically public evidence.
- Remove temporary verification hooks and trace, verify schedules stay disabled and production endpoints remain published.
- Remove temporary SSH listeners/rules where present, without removing administrator access.
- Verify final repository/submission contents, complete AI usage evidence where available, and provide assessor access through the required private channel. No assessor message has been sent.

Passing completed checks is not a guaranteed score. Historical and local evidence remain labelled by environment.

Latest functional result: shortage 409, unconfirmed stock 503, one accepted identity after replay, cross-merchant CS ticket 8, M005 purchase ticket 9, no purchasing order/payment changes, reader INSERT permission false. Finance replay HTTP 409 rejected / 200 refunded and zero additional Payment calls (three total). Private M003 purchase reply confirms soap 22 / requested 100 and ice cream 17 / requested 10, CS ticket 10. The changed-total test expectation was incorrect because client totals are not identity; a changed-quantity test is prepared. That earlier command-preparation state was superseded: WF5 and cleanup passed in records 33–34.

Current VPS screenshots: [reviewed gallery](../VPS-SCREENSHOT-GALLERY.md). Twelve reviewed captures are saved; the actual Ops alert and digest screenshot is complete. API delivery receipts are labelled separately. See the VPS capture tracker for remaining monitoring/submission items.

## Current documentation closeout

Core functional checks, WF5, hook removal, reviewed Ops capture, monitoring history audit and public repository push are complete. See [current evidence map](../../docs/09-requirement-evidence-map.md) and [readiness](../../docs/04-readiness-checklist.md) for the authoritative current state. Remaining limits are some ideal execution/monitoring UI captures, complete measured model billing, full new-host restore and business stakeholder validation. The participant still sends the instructor private access DM. An 18-slide presentation, coded BRD/PRD and hands-on walkthrough explain the implemented business flows without claiming these remaining items are finished.
