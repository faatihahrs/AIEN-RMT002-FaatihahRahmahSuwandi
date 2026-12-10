# Local screenshot progress

Updated 10 December 2026. This index separates verified test results from screenshots still awaiting capture and visual review. Do not mark an item complete merely because a test passed. No VPS work is included.

| Capture group | Verified result to use | Screenshot status |
| --- | --- | --- |
| WF5 central alert | Execution 723; Mock Notification ID 12; business key LOCAL-WF5-FORMAT. Details in wf5/30-local-alert-verification.md | Reviewed: execution capture accepted; Console needs full row; Telegram needs privacy-clean recapture |
| WF1 stock | Visible checks and full stock branch; safeguards/30–31 | Final wide canvas, validation/save, Merge, Sync and uniqueness result awaiting review |
| WF1 order | Main endpoint routing/concurrent-repeat tests; safeguards/32–33 | Visible Switch and selected response execution captures awaiting review |
| WF1 digest | Scoped MCP and independent SQL agreement; empty branch stops and invokes WF5; safeguards/34 | Canvas, MCP execution, readable digest and SQL result awaiting review |
| WF2 tools | Actual scoped MCP calls; existing safeguards results | Readable canvas/Executions and safe tool output awaiting review |
| WF3 assistant | Dev-set, purchasing and guardrail tests; safeguards/19–26 | Answer, structured output, purchase/CS and controlled fallback captures awaiting review |
| WF3b Telegram adapter | Local simulated routing/outbound welcome only | Canvas can show prepared design; real incoming chat remains HTTPS-dependent |
| WF4 compensation | Existing approve execution 628 and decline 631; safeguards/21 and 28 | Three readable canvas sections, decisions and matching ledger captures awaiting review; no new payment needed |
| Monitoring | Historical local Kuma/watchdog/slow/zero tests | Review existing evidence; a fresh full Kuma cycle has not been claimed complete |

## Capture procedure

1. Maximise the browser and use a readable zoom. Split large workflows into sections.
2. Open existing executions instead of pressing Execute again.
3. Save numbered images in the corresponding wf1–wf5 folder.
4. Check each image for secrets and readability, then update this index and the relevant evidence note.
5. Leave schedules paused. Keep local workflow webhooks published; leave incoming Telegram and temporary test endpoints unpublished.

Next phase, after the three WF5 images: WF1 stock, order and digest. Continue through WF2/3, WF4 and monitoring using the [full checklist](SCREENSHOT-CHECKLIST.md). Public HTTPS, real Telegram ingress and native Finance buttons remain deferred to a separately authorised VPS stage.

## Canvas refresh completed — 10 December 2026

[Updated gallery](LOCAL-CANVAS-GALLERY.md): 40 actual local editor captures covering WF1–WF5 and the prepared WF3b adapter, with overviews and closer sections. The capture session did not run workflows, publish drafts, trigger payments or change schedules. Separate executed/business-result captures remain governed by the earlier table; this update completes the design-canvas refresh only.

## WF1 runtime evidence session

The [WF1 execution/Console notes](wf1/61-local-execution-console-capture-notes.md) provide verified execution IDs, filenames and instructions. Begin with stock execution 688 and Console Sync rows 54/55. [Read-only SQL evidence](wf1/60-local-stock-sql-check.txt) records 205 rows / 205 unique keys. The new runtime screenshots are pending capture/review.

## WF1 execution/Console capture batch completed

[WF1 runtime gallery](wf1/78-local-execution-console-gallery.md): 23 images captured from existing local execution/Console data. Stock-save/Merge/Sync, order decisions/replay, digest result/failure and M009 failure rows are covered. No new events or payments were triggered. Actual Telegram chat digest, dedicated retry/new-stock-out/slow evidence review and final wide executed-canvas/publication proof remain open. API delivery receipts are not marked as chat screenshots.
