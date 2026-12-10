# WF4 local verification

Published workflow Rs2xxjwZmx1bEnMv. Authenticated webhook /webhook/h8mart-compensation.

HM-SP-001: Rp10000 voucher VC-00001; repeated events retained one voucher. HM-SP-002: Rp30000 voucher VC-00002; fail-next=1 transient Payment outage recovered. Total payment calls 9 = 2 vouchers + 3 refunds + 1 transient retry + 3 permanent-failure attempts.

HM-SP-003: Rp80000 auto refund RF-00001, approved_by auto. HM-SP-004: Rp296000 waited, local Finance approve resumed execution 174, refunded once RF-00002. HM-SP-005: Rp224000 local decline resumed execution 175, status rejected, no payment_ref. HM-SP-008: Rp80000 refunded RF-00003. Replayed HM-SP-004 event did not create another refund.

HM-SP-099: Finance approve resumed execution 179; permanent Payment failure exhausted three attempts, status failed, dead-letter business key HM-SP-099 attempts 3; WF5 execution 181 succeeded with Ops alert.

Local approval uses signed n8n Wait resume links sent to Finance as text. Fixed query concatenation to preserve signature. Genuine Finance identity is not authenticated in this local alternative: possession of signed resume URL authorizes the decision. VPS HTTPS Telegram Send and Wait/Approve Within Chat remains a deployment enhancement.

Only mock Payment/Notification APIs were used; no real funds. Policy documented in docs/wf4-policy.md.

## Current local version — 10 December 2026

The earlier fixture runs above are historical. New safeguards add current eligibility/amount rechecks, serialized claims, changed-event review, uncertainty handling and readable HTTP business responses. Finance remains pending without a business expiry; invalid decisions loop back without paying, and valid terminal decisions are not changed. Current proof: `../safeguards/21-local-finance-lifecycle.json`, `28-invalid-finance-decision-wait.json` and the local index in this folder. Native verified Telegram callback identity remains future work; a query actor is not independent identity proof. Do not reset or replay old payments to collect screenshots.
