# WF1 execution and Console gallery

Captured 10 December 2026 from existing local results. **No events, stock updates, payments, retries, workflow edits, publication, schedule changes or VPS operations were triggered for this capture session.**

The 23 images below use the actual n8n/Console UI. Execution headers and business-result views are paired where useful. Saved historical executions can show an earlier layout; the current design is in the separate 40+ canvas gallery. Do not describe a node inspection or partial/manual execution as a newly completed full stock run.

| Image | What it demonstrates |
| --- | --- |
| [62-local-stock-execution-688-overview.jpg](62-local-stock-execution-688-overview.jpg) | Saved main WF1 execution 688: header, status and overview. Use node-result captures for readable detail; no new full sync is claimed. |
| [63-local-stock-save-result.jpg](63-local-stock-save-result.jpg) | Successful saved merchant result: M012, ok=true, 16 rows, zero new stock-outs; atomic apply_shop call visible. |
| [64-local-catalogue-merge-output.jpg](64-local-catalogue-merge-output.jpg) | Merge filtered to catalogue SKU-001 / product P001. Filter applies only to the evidence view. |
| [65-local-console-sync-runs.jpg](65-local-console-sync-runs.jpg) | Console Sync history includes runs 55/54: 11/12 shops, 188 refreshed records each. |
| [66-local-order-accepted-execution-700.jpg](66-local-order-accepted-execution-700.jpg) | Main WF1 accepted-order execution 700. |
| [66b-local-order-accepted-result-700.jpg](66b-local-order-accepted-result-700.jpg) | Code 200, accepted synthetic order LOCAL-ROUTE-9a30ebe9-OK. |
| [67-local-order-shortage-708-execution.jpg](67-local-order-shortage-708-execution.jpg) | Main WF1 shortage execution 708. |
| [67-local-order-shortage-708-result.jpg](67-local-order-shortage-708-result.jpg) | Code 409: SKU-005 requested 20, available 19. |
| [68-local-order-low-stock-707-execution.jpg](68-local-order-low-stock-707-execution.jpg) | Main WF1 low-stock execution 707. |
| [68-local-order-low-stock-707-result.jpg](68-local-order-low-stock-707-result.jpg) | Code 200 with stok_menipis warning. |
| [69-local-order-unconfirmed-709-execution.jpg](69-local-order-unconfirmed-709-execution.jpg) | Main WF1 unconfirmed-stock execution 709. |
| [69-local-order-unconfirmed-709-result.jpg](69-local-order-unconfirmed-709-result.jpg) | Code 503, stock_unconfirmed, no order created; this unmapped test customer has no reminder registered. |
| [70-local-console-order-records.jpg](70-local-console-order-records.jpg) | Console displays the two saved OK/LOW synthetic orders. Exact database duplicate checks are in safeguards/33; UI alone is not a uniqueness query. |
| [71-local-order-replay-701-execution.jpg](71-local-order-replay-701-execution.jpg) | Main WF1 repeat execution 701. |
| [71-local-order-replay-701-result.jpg](71-local-order-replay-701-result.jpg) | Code 200 with replayed=true and original OK order ID. |
| [72a-local-digest-test-execution-713.jpg](72a-local-digest-test-execution-713.jpg) | Isolated local digest harness execution 713, not the main WF1 workflow. |
| [72b-local-digest-result-713.jpg](72b-local-digest-result-713.jpg) | Verified reference-day counts/rates and MCP cancellation-reason output. No scope token exposed. |
| [73a-local-digest-telegram-receipt-713.jpg](73a-local-digest-telegram-receipt-713.jpg) | Existing Telegram API receipt for digest message 499; not a Telegram chat screenshot. |
| [73b-local-digest-telegram-receipt-text.jpg](73b-local-digest-telegram-receipt-text.jpg) | Additional view of the existing digest delivery receipt/text; not an end-user chat image. |
| [74a-local-empty-digest-execution-717.jpg](74a-local-empty-digest-execution-717.jpg) | Isolated local empty-fixture execution 717 fails as intended; no new source failure triggered. |
| [74b-local-empty-digest-failure-717.jpg](74b-local-empty-digest-failure-717.jpg) | Explicit empty-digest failure node; source error is expected. |
| [75-local-console-stock-M003.jpg](75-local-console-stock-M003.jpg) | Current Console stock for M003. Existing zeros do not prove a newly detected stock-out transition. |
| [76-local-console-M009-dead-letter.jpg](76-local-console-M009-dead-letter.jpg) | Current safe M009 dead-letter rows show three exhausted attempts. |

## Review and remaining requirements

- The stock save, catalogue match, two Console Sync rows, accepted/409/low-stock/503/replay results, saved order rows, digest result, empty-digest failure and M009 dead-letter have been captured. Key result/Console images were visually checked. Two misframed captures were discarded rather than counted.
- [60-local-stock-sql-check.txt](60-local-stock-sql-check.txt) supplies the actual 205/205 uniqueness check. [77-local-digest-sql-check.txt](77-local-digest-sql-check.txt) records a fresh read-only independent comparison of the existing report day.
- The Telegram API receipt confirms delivery of message 499, but the rubric's actual Ops-chat digest screenshot is still outstanding. It was not fabricated from API data.
- Retry/request-count, a newly positive-to-zero product transition and slow-run evidence still need their final dedicated image review. A current zero quantity or cumulative call count alone does not prove a new transition or one particular retry sequence.
- A wider executed-canvas view with publication state should be finalised when consolidating the full submission. These saved executions may contain earlier layouts and the editor has a draft; no draft was published to improve a screenshot.
- Credentials, authentication headers, scope tokens, Kuma push settings and signed Finance links were not opened for these captures. Final repository-wide privacy review still includes older images, especially the Telegram sidebar issue documented in WF5.

This completes the requested local execution/Console capture batch, not every milestone submission requirement.
