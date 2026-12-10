# WF1 execution and Console capture session

Owner: Faatihah Rahmah Suwandi. Updated 10 December 2026. Environment: local only. Existing results are used; no new sync, order or payment was triggered while preparing these notes.

## Verified execution selection

- Main WF1: `YJX2VMM8C7a1DccI`.
- Stock execution **688**, started **10 December 2026, 13:23:29 WIB**, has Success status and includes the new visible stock checks. Use it rather than older 656 when showing those checks.
- The latest Console Sync rows observed were **55 and 54**. Do not infer that a timestamp in the run table equals a later manual node/re-execution timestamp; capture and label the actual displayed run and execution IDs separately.
- Read-only database verification found **205 total rows / 205 unique keys**. The exact observed SQL and Sync rows are recorded in [60-local-stock-sql-check.txt](60-local-stock-sql-check.txt).

## Capture order and status

The initial filename plan below is retained for context. Actual captures now use `.jpg` and are indexed with accurate completion/remaining status in [78-local-execution-console-gallery.md](78-local-execution-console-gallery.md). Do not interpret the old pending plan as the current capture status.

| Order | Filename in this folder | Capture | Status |
| --- | --- | --- | --- |
| 1 | `62-local-stock-execution-688.png` | WF1 Executions, ID 688 and Success; executed stock branch. Split into suffix a/b if needed | Pending capture/review |
| 2 | `63-local-stock-save-result.png` | Validate and Save Merchant Stock in execution 688; successful shop's input and returned result. Capture M009 separately as 63b if useful | Pending capture/review |
| 3 | `64-local-catalogue-merge-output.png` | Catalogue Merge output showing SKU/product ID; include the selected item/output context | Pending capture/review |
| 4 | `65-local-console-sync-runs.png` | Console Sync rows 54 and 55, or the actual latest two if changed; include shop/record counts | Pending capture/review |
| 5 | `66-local-order-accepted-execution.png` | Existing main WF1 execution 700; 200 accepted path | Pending capture/review |
| 6 | `67-local-order-shortage-execution.png` | Existing main WF1 execution 708; 409 shortage path | Pending capture/review |
| 7 | `68-local-order-low-stock-execution.png` | Existing main WF1 execution 707; accepted with low-stock warning | Pending capture/review |
| 8 | `69-local-order-unconfirmed-execution.png` | Existing main WF1 execution 709; 503 unconfirmed path | Pending capture/review |
| 9 | `70-local-console-order-records.png` | Console Order: LOCAL-ROUTE-9a30ebe9-OK and LOCAL-ROUTE-9a30ebe9-LOW each saved once | Pending capture/review |
| 10 | `71-local-order-replay-result.png` | Existing equivalent repeat execution 701–705, with replayed true; do not send again merely for an image | Pending capture/review |
| 11 | `72-local-digest-mcp-execution.png` | Existing harness H8VisibleDigestTest, execution 713, successful actual MCP and Telegram. Label it a local isolated test, not the main workflow | Pending capture/review |
| 12 | `73-local-telegram-digest.png` | Matching readable Ops digest with reference date and cancellation reasons | Pending capture/review |
| 13 | `74-local-empty-digest-execution.png` | Harness execution 717 fails on empty fixture before MCP/send; WF5 handler 718 succeeds. Label both accurately | Pending capture/review |

## How to capture stock evidence

1. Open main WF1 and select Executions. Choose **13:23:29** on 10 December and verify the header says **ID 688** and Success. Alternatively open `http://localhost:5678/workflow/YJX2VMM8C7a1DccI/executions/688`.
2. Close the node panel and capture the executed stock path with ID/status. Use separate readable views for the merchant loop and final checks. Not every IF branch should be green: only the branch chosen by that run executes.
3. Open **Validate and Save Merchant Stock** in that existing execution. Choose a successful shop's item/run and show input plus output. The output may wrap the result under `result`; show the actual fields rather than expecting a particular table layout. Do not Execute step.
4. Open **Gabungkan Stok dan Katalog**, select a catalogue item with SKU and product_id, and capture its output. This Merge appends the result packet and catalogue; **Cocokkan SKU Katalog** then matches newly out-of-stock rows. A run with zero new stock-outs cannot show a newly changed stock-out item; do not fabricate one.
5. Open Console → Sync and capture the two saved rows. Different elapsed times are normal; zero new stock-outs does not mean all products are in stock.

## How to capture order evidence

Existing main executions at approximately **13:32:30–31 WIB** on 10 December are indexed below. The ID in the header is the reliable selection check.

| ID | Expected completed response node |
| --- | --- |
| 699 | Balas 422 Tidak Valid |
| 700 | Balas 200 Order Diterima, first accepted test |
| 701–705 | Equivalent 200 repeats; inspect the saved output for replayed true |
| 706 | Balas 409 Konflik Order ID |
| 707 | Balas 200 Stok Menipis |
| 708 | Balas 409 Stok Kurang |
| 709 | Balas 503 Stok Belum Terkonfirmasi |
| 710 | Balas 409 Produk atau Order Perlu Review, unknown SKU |
| 711–712 | Balas 422 Keputusan Database |

A workflow Success status means it handled the request. It can legitimately return HTTP 409 or 503; this is not an execution failure. The database checks and order saving remain one atomic operation before the Switch.

Console does not display the response history of previous Picu Event requests. Use the existing execution response for old tests. If fresh Console HTTP-response images are later needed, prepare clearly labelled new tests deliberately; do not send compensation fixtures. The current session starts with stock evidence and does not require new events.

## Digest and remaining criteria

Populated digest 713 used reference day **2 December 2026**: 162 orders, 25 cancelled/failed (15.43%), 111 of 134 deliveries on time (82.84%), with scoped MCP reasons. Independent SQL comparison is recorded in safeguards/34-visible-digest-checks.json. Its harness is unpublished; existing executions remain readable. Never expose scope tokens in tool inputs.

Historical retry/request-count, new-stock-out and slow/zero tests remain in this folder and the safeguards index. Their final visual proof must still be reviewed. The new canvas gallery is design evidence, not proof of those outcomes. Keep all three schedules disabled, do not register Telegram locally, and do not change the VPS.

## Capture session completed

The assistant captured 23 actual UI images, including stock output, Merge, Console Sync, accepted/shortage/low-stock/unconfirmed/replay results, Console orders, isolated digest results/failure and M009 dead-letter. See the [actual gallery](78-local-execution-console-gallery.md). Telegram API receipt images are explicitly labelled receipt evidence; the actual Ops-chat screenshot remains outstanding. No new events, stock syncs, payments or VPS operations were run.
