# Central Error Workflow verification

3 December 2026. Existing n8n localhost:5678.

Controlled production webhook execution 79 intentionally threw an error containing merchant_id=M009. WF5 execution 80 ran in error mode and succeeded. Telegram response confirmed group H8Mart - Tim Ops. Alert contained workflow, failed node, WIB time, business key M009, error message and execution link. Telegram retry: three attempts, 2000 ms wait.

Temporary test workflow unpublished after verification. WF5 remains published. WF1-WF4 are not built or linked yet. Dead-letter source handling, heartbeat, watchdog and slow-run monitoring remain outstanding; this evidence covers only the central Error Trigger and group alert.
