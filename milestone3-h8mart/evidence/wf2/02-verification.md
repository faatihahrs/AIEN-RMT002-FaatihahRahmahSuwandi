# WF2 MCP tool verification

3 December 2026. Existing n8n localhost:5678. Published workflow SsoNv1JR9wLSPgyi. Streamable HTTP endpoint /mcp/h8mart-merchant-tools, Header Auth required. Credential uses mcp_reader against h8mart-ops-postgres-1/h8mart.

MCP initialize, tools/list and tools/call succeeded for all three parameterized Postgres tools. Merchant M003/reference date: 15 orders, 9 cancelled/failed, cancel rate 60%; 6 delivered, 3 on time, SLA 50%; 8 stock-out cancellations. SKU-007 stock is zero. Independent SQL confirmed order, SLA and stock results. INSERT with mcp_reader was rejected: cannot execute INSERT in a read-only transaction.

Cancellation-note examples are labelled UNTRUSTED_CUSTOMER_DATA, including the seed's adversarial note. Tools do not execute note content. WF3 must apply its own prompt-injection guardrails when using these results.

Tool inputs are merchant_id and report_date (empty string uses core.data_info), or merchant_id and sku (empty string lists all stock). Query values are bound parameters, not SQL interpolation.

Historical status at the time of this 3 December report: agent/digest integration was pending. Update 10 December: actual scoped WF3 agent calls and WF1 deterministic MCP digest have since passed local tests. See safeguards/19-final-local-ai.json, 23-digest-mcp-sql.json and 34-visible-digest-checks.json in the parent evidence directory. Exported credential IDs remain placeholders.
