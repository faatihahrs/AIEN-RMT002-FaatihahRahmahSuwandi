# Model usage review

The 10 December VPS audit found **13 `tokenUsageEstimate` records across 7 WF3 executions**. They contain prompt estimates and zero-valued completion fields. The zeros do **not** prove no completion tokens were generated. No complete provider usage_metadata, invoice or billed token totals were present in the inspected execution data.

These records are retained in [audit 37](37-vps-monitoring-usage-audit.json), labelled estimated. They are not summed and presented as invoiced usage. The LLM cost in documents 02–03 remains its dated planning assumption, not measured cost for these tests. Complete billing measurement is an explicit evidence limitation; no rate or cost has been invented.
