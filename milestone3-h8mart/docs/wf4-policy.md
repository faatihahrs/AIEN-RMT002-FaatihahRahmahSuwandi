# WF4 policy

Voucher: positive delay <=15 minutes Rp10000; <=30 Rp20000; above 30 Rp30000 maximum. Refund only for core order status failed and payment captured; amount always core.orders.total_amount. <=Rp100000 auto; >Rp100000 Finance approval. Idempotency key is h8mart-{voucher|refund}-{order_id}. Duplicate events do not create another pending approval or call Payment. Local approval uses Wait webhook; unknown decisions are rejected. The current VPS uses authenticated Finance approval via Telegram Send and Wait.

Local safeguards enforce current eligibility and amount again before payment. An unexpected amount mismatch stops payment and alerts Ops without automatically sending a replacement approval. Pending Finance approvals have no business time expiry. Completed/rejected decisions cannot authorize another payment through replay. A later increased delay keeps the first issued voucher and flags Ops; it does not issue a difference automatically. The case uses captured status plus stored total as the full-refund amount; this is not independent settlement proof.

Payment errors can be uncertain. Reviewed reconciliation reuses the same key and amount, and notification-only retries contain no Payment node. The mock loses provider idempotency memory on restart. See `06-safeguards.md` before replaying any interrupted payment.

## Local HTTP responses (10 December 2026)

All three authenticated entry paths (`h8mart-compensation`, `delivery-late`, and `order-failed`) now use Respond to Webhook instead of immediate generic acknowledgment. Invalid event/delay returns 422; missing order returns 404; ineligible refund returns 409. Confirmed payment returns 200 with `refunded` or `voucher_issued`, amount and provider reference. Completed duplicate requests return that stored result with `replayed: true`. An action already being processed returns 202 `processing`, without a second Payment call.

New Finance requests return 202 `pending_approval` before sending the Finance message and entering Wait. The original HTTP request does not remain open, and the resumed Finance branch does not send another response to it. Repeating the original event reads the latest ledger result. A first failed/uncertain Payment attempt returns 502 `review_required`; later replays return 409 `payment_review_required` and do not retry payment. Ops/WF5 error handling remains active.

A successful payment response confirms the payment ledger, not customer notification delivery. Notification failure remains a separate Ops review and notification-only retry. No new SQL migration is needed for these HTTP changes. Initially tested locally; the current VPS deployment also verifies these business responses with native Finance approval. Synthetic test order IDs start with `LOCAL-RESP-`; the Finance test for Rp100001 remains waiting for a decision.

See `evidence/safeguards/15-wf4-http-responses.json`: 13 passing cases, including six simultaneous requests producing only one mock Payment call and one completed ledger row.

Local Finance approval messages now use HTML text links labelled Approve refund and Decline refund. Long signed resume URLs are hidden behind those labels; existing query separators are HTML escaped. These are browser links, not native Telegram approval buttons. A fresh mock Rp100001 request reached Wait after the Telegram send step (evidence 18). Older already-sent messages keep their old formatting. No decision was made automatically.

Final local review completed fresh approve/refund and decline/reject cycles, then repeated signed resume URLs and original events without extra Payment calls (evidence 21). The final eligibility/amount mismatch is persisted as failed so later replays remain review required (migration 06; evidence 20 and 22). These local signed-link tests are separate from native Telegram identity verification.

An invalid local Finance decision/actor now returns to the Wait node while leaving pending approval unchanged. It does not strand the request or create a Payment claim. Evidence 28 checks an invalid actor followed by a valid approval of the same waiting execution.

## Current VPS decisions — 10 December 2026

Native Finance sender allowlist and Approve/Decline passed. The user declined fixture `VPS-CLOSE-20261210-APPROVE` and approved fixture `VPS-CLOSE-20261210-DECLINE`. The latter refunded Rp100001 as RF-00002. Total tested provider calls remained three after replay checks, and no Finance execution was waiting at audit 37. Older signed browser-link descriptions above refer to the local environment. See deployment evidence 27–30 and the current VPS guide.
