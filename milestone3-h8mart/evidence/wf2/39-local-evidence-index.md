# Local evidence index: Scoped read-only merchant tools

Owner: Faatihah Rahmah Suwandi. Updated 10 December 2026. Local verification and historical records are distinguished below. No VPS deployment is claimed.

| Requirement | Evidence files | What the result supports |
| --- | --- | --- |
| Three tools and reader restriction | [01-mcp-tool-calls.json](01-mcp-tool-calls.json); [02-verification.md](02-verification.md) | KPI, cancellation reasons and stock; reader INSERT denied in historical test |
| Actual agent calls | [19-final-local-ai.json](../safeguards/19-final-local-ai.json) | Ten dev-set and six purchasing cases exercised scoped tools |
| Actual digest MCP client | [23-digest-mcp-sql.json](../safeguards/23-digest-mcp-sql.json); [34-visible-digest-checks.json](../safeguards/34-visible-digest-checks.json) | WF1 calls WF2 with scoped merchant context |
| Confirmation-aware stock tool | [22-confirmation-and-final-check.json](../safeguards/22-confirmation-and-final-check.json); [24-unconfirmed-and-access-answers.json](../safeguards/24-unconfirmed-and-access-answers.json) | Saved quantity differs from confirmed availability; cross-shop denial |

## Screenshot work remaining

Capture the WF2 canvas/Executions and an actual WF3-triggered tool call with safe merchant/date parameters and result. Exclude scope tokens. Include reader-write rejection and one digest MCP execution for the additional criteria.

Canvas design alone is not execution evidence. Screenshot completeness and visual privacy review are tracked in [local capture progress](../LOCAL-CAPTURE-PROGRESS.md) and the [full checklist](../SCREENSHOT-CHECKLIST.md). Use existing executions; do not repeat payments solely for images.

## Updated canvas captures

New numbered **40+** overview and closer section screenshots are available in the [local canvas gallery](../LOCAL-CANVAS-GALLERY.md). Use these for the current design; the older numbered 20 canvas is historical. These editor views do not replace executed-node, Executions-list or business-result evidence.
