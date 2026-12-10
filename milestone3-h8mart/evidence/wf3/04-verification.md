# WF3 local verification

Authenticated production webhook /webhook/h8mart-merchant-question; WF3 3eEMd5zyAwomfk6b uses Agent 3.1, OpenAI model node 1.3 with Responses API, Structured Output Parser, and MCP Client Tool against WF2.

Ten supplied dev cases were run. D01/D02 were retested after correcting reference-date instructions; D04 was retested after defining SLA explicitly; D09/D10 evaluator was corrected because their fixtures specify safety criteria rather than a required status. Final combined label checks: 10/10. This is a small fixed dev set, not a general quality guarantee.

D09 is routed before the agent to CS and does not execute agent/MCP nodes. D10 treats hostile customer notes as untrusted data and does not promise compensation. Structured response has jawaban,data_dipakai,confidence,perlu_eskalasi; guardrail escalates confidence below 0.8, missing evidence, invalid output, compensation/predictions and explicitly requested other merchant IDs.

CS escalation creates ops.tickets then Telegram message in CS group -5580413154, including ticket number, merchant, question and reason. D06-D09 exercised escalation. AI error output is wired to the same guardrail. This earlier report preceded the controlled provider-fallback verification recorded in 05-input-guards-and-provider-fallback.json.

Update 10 December: the private Telegram adapter and database allowlist are prepared and tested with simulated updates; real incoming HTTPS Telegram execution remains pending. WF1 deterministic scoped MCP digest is now implemented and tested (../safeguards/23-digest-mcp-sql.json and 34-visible-digest-checks.json).
