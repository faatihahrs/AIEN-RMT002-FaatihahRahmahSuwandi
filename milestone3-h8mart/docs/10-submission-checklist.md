# Submission checklist

Updated 10 December 2026. Public target: `faatihahrs/AIEN-RMT002-FaatihahRahmahSuwandi`, folder `milestone3-h8mart`.

## Verified core deployment

- Local and VPS core tests are recorded separately.
- Current stock, order, assistant, private Telegram, Finance and central alert checks passed.
- Schedules disabled; required Production webhooks available; temporary test endpoints removed.
- Password-protected Console and private database/MCP boundaries checked.
- Current screenshots and actual Ops alert are reviewed and indexed.

## Before the final handoff

- Current monitoring/usage audit reviewed: Up/Down history recorded; only prompt estimates available, not complete billing.
- Reviewed folder and final audit additions are pushed to public `main`; the verified audit snapshot is ae8edee. See GitHub history for the latest documentation receipt.
- Send the repository link and the completed private assessor message to the instructor yourself; no instructor DM has been sent by the assistant.
- Fill the webhook token only in the private DM, never this repository. Do not give the instructor a database, n8n editor or server password for the limited smoke test.
- Keep EC2 running until marking is complete.
- Remove temporary inbound TCP 2222 if it remains. Retain required SSH/Instance Connect and HTTP/HTTPS rules.

See [access-message template](11-assessor-message-template.md), [VPS guide](08-vps-guide.md), [capture tracker](../evidence/VPS-CAPTURE-PROGRESS.md), and the unchanged instructor [submission guide](../guide/submission.md). No guaranteed score is claimed.
