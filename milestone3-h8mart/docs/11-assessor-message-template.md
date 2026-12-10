# Private assessor message template

Copy this into a private DM to the instructor, then fill the token there. The token is intentionally absent from this public file.

**Milestone P3 · Faatihah Rahmah Suwandi**

Repository: https://github.com/faatihahrs/AIEN-RMT002-FaatihahRahmahSuwandi/tree/main/milestone3-h8mart

- Base URL: https://h8mart-aien2frs.duckdns.org
- WF1 order.created: `/webhook/h8mart-order-created`
- WF3 merchant assistant: `/webhook/h8mart-merchant-question`
- WF4 delivery.late / order.failed: `/webhook/h8mart-compensation`
- Header name: `X-H8Mart-Token`
- Assessment token: **[insert the private VPS Header Auth value here, only in the DM]**
- Telegram bot: `@aien2frs_bot`
- Private Telegram merchant assistant: implemented and tested; registered test shop M003.

Stock sync has run on the VPS. Repeating schedules are disabled for marking; required Production webhooks remain published. The VPS will remain running until marking is complete.

This file is a template, not proof that the DM or final push has been sent. Never paste a masked n8n `__n8n_BLANK_VALUE...` placeholder as the token.

The helper `docs/deployment/prepare-private-assessor-message.py` can fill this template privately on the VPS from the existing Header Auth credential. It does not change credentials or send a DM, and its private output must never be added to Git.
