# Telegram team routing

Bot: @aien2frs_bot

| Team | Group chat ID |
|---|---|
| Ops | -5378984812 |
| Finance | -5382260881 |
| CS | -5580413154 |

Token remains in n8n Credentials only.

## Private merchant assistant (local preparation, 10 December 2026)

`wf3b-telegram-merchant-chat.json` implements the instructor's separate Telegram adapter: latest installed Telegram Trigger v1.5 → private-message validation → `ops.telegram_merchants` lookup → existing WF3 webhook → readable reply. The existing approved private tester is mapped to M003 locally. The customer stock reminder mapping remains separate. No order creation, price changes or payments are added to chat.

The local adapter is imported but unpublished because Telegram cannot deliver updates to localhost. Do not publish it locally or use Listen for Test Event with the shared bot: a bot has one webhook and this could replace its public receiver. Internal WF3 URL uses `http://127.0.0.1:5678/webhook/h8mart-merchant-question`, which calls the same n8n instance from inside its container. Reuse existing Header Auth and Telegram credentials.

Unregistered chats and groups receive a polite refusal without calling WF3. Registered `/start` or `/help`, missing text, and oversized text receive capability guidance. Allowed text uses the database merchant identity, never a merchant ID supplied in the text. WF3 remains responsible for scoped tools, confidence checks and CS escalation. Long replies are split and dynamic Telegram text is HTML escaped.

Local evidence: `evidence/safeguards/17-local-telegram-chat.json` records eight checks with simulated Telegram updates, including actual WF3/MCP answers and two CS escalations. One real outbound welcome was acknowledged by Telegram. This does not prove inbound Telegram delivery. Temporary authenticated test endpoints were unpublished after verification. The final public incoming test is deferred until local review passes and the user requests VPS work. No VPS changes were made.
