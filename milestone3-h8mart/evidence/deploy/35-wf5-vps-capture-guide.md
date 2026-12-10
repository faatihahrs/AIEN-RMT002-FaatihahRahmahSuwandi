# Final VPS WF5 evidence capture

Verified controlled source: execution 1404 (expected error/HTTP 500). Handler: WF5 execution 1405 (success). Mock Notification ID 4, business key `VPS-WF5-CLOSE-20261210`. No payment action attempted; provider count remained 3.

1. Open `https://h8mart-aien2frs.duckdns.org/workflow/u45u6fvoRfmuOlYh/executions/1405`. Capture success and all executed WF5 nodes. Save as `evidence/wf5/50-vps-execution-1405.png`.
2. Open protected HTTPS Console → Mock API → Notifications. Capture notification 4 with the business key and readable message. Save as `evidence/wf5/51-vps-notification-4.png`.
3. Capture the matching Ops Telegram alert, showing only the chat content. Save as `evidence/wf5/52-vps-ops-alert.png`.

Keep passwords, webhook token values and unrelated conversations out of screenshots. The original supplied Telegram images include sidebars and have not automatically been copied into public evidence. Screenshot files remain pending until supplied and reviewed.

Console username: `h8mart-review`. The generated password remains only at `/home/ubuntu/h8mart-deploy-20261210/console-login-private.txt` on the VPS; it is not part of repository evidence.
