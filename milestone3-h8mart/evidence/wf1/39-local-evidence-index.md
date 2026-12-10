# Local evidence index: Stock, order intake and daily digest

Owner: Faatihah Rahmah Suwandi. Updated 10 December 2026. Local verification and historical records are distinguished below. No VPS deployment is claimed.

| Requirement | Evidence files | What the result supports |
| --- | --- | --- |
| Stock sync twice and unique keys | [25-final-stock-and-alerts.json](../safeguards/25-final-stock-and-alerts.json); [31-visible-stock-pipeline.json](../safeguards/31-visible-stock-pipeline.json) | 205 saved keys, 205 unique; 11/12 shops and 188 refreshed records |
| Visible stock checks | [30-visible-stock-checks.json](../safeguards/30-visible-stock-checks.json) | 12 branch combinations and 30-second boundary |
| Order results and repeated IDs | [32-visible-order-routing.json](../safeguards/32-visible-order-routing.json); [33-visible-order-routing-live.json](../safeguards/33-visible-order-routing-live.json) | Actual published endpoint; six simultaneous equivalent requests save one order |
| Scoped MCP digest and independent SQL | [23-digest-mcp-sql.json](../safeguards/23-digest-mcp-sql.json); [34-visible-digest-checks.json](../safeguards/34-visible-digest-checks.json) | Counts/rates match; empty digest stops before MCP/success delivery |
| Earlier retry, new stock-out and slow/zero tests | [05-sync-result.json](05-sync-result.json); [06-sync-second.json](06-sync-second.json); [02-insufficient-stock.json](02-insufficient-stock.json); [04-slow-result.json](04-slow-result.json); [07-zero-result.json](07-zero-result.json) | Historical local evidence; retain the original test date and context |

## Screenshot work remaining

Capture readable stock/order/digest canvas sections and Executions, catalogue Merge/product ID output, two Sync runs and uniqueness query, retry with request counts, new stock-out, 200/409/503/low-stock/replay results and Telegram digest. Do not expose Kuma or scope tokens.

Canvas design alone is not execution evidence. Screenshot completeness and visual privacy review are tracked in [local capture progress](../LOCAL-CAPTURE-PROGRESS.md) and the [full checklist](../SCREENSHOT-CHECKLIST.md). Use existing executions; do not repeat payments solely for images.

## Updated canvas captures

New numbered **40+** overview and closer section screenshots are available in the [local canvas gallery](../LOCAL-CANVAS-GALLERY.md). Use these for the current design; the older numbered 20 canvas is historical. These editor views do not replace executed-node, Executions-list or business-result evidence.

## Current execution/Console capture session

Start with [capture notes](61-local-execution-console-capture-notes.md): stock execution **688** contains the new visible checks; Console rows **54/55** and **205/205 unique stock keys** were checked read-only in [SQL evidence](60-local-stock-sql-check.txt). Order execution IDs and planned screenshot filenames are filled in. Images remain pending until reviewed. No new events or VPS actions were triggered to prepare these notes.

## Captured execution and Console results

[Actual screenshot gallery](78-local-execution-console-gallery.md): 23 local images from saved executions and Console records, paired with captions and honest remaining gaps. Stock uniqueness and independent digest SQL checks are recorded in files 60 and 77. This replaces the initial request for the user to capture the first batch; images were captured directly by the assistant.
