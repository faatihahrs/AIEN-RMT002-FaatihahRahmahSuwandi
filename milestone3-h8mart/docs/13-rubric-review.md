# Provisional rubric review · 10 December 2026

This is a participant evidence review, not an assessor score. Provisional range: **80–90/100** if the external production smoke tests pass and private access reaches the assessor. The category ranges are uncertainty estimates, not a grading formula. The additive envelope below is 80–91, rounded to an approximate overall 80–90 because a single missing proof may affect several categories. Do not add a presentation bonus: the case and hands-on guide say the W3D4 presentation is not graded.

| Area | Maximum | Plausible range | Evidence and deduction risk |
| --- | ---: | ---: | --- |
| Business requirements and solution design | 15 | 12–14 | Sourced problems, coded maps, human/AI decisions, translation and ROI. Complete actual model billing absent. Baseline and business sign-off unvalidated. |
| n8n build | 20 | 17–19 | Real stock/order/digest and Telegram runs, correct timezone, Merge/If/Switch, publication. Some readable final VPS execution images remain incomplete. |
| Integration and MCP | 15 | 13–14 | SQL roles, scoped real tool calls, private APIs, three groups, native Finance and replay checks. Ideal trace screenshots partial. |
| AI automation | 10 | 8–9 | Structured answer, fallback, dev set/injection and actual merchant chat. Hidden questions still assessor-dependent. |
| Reliability and monitoring | 15 | 10–12 | Retry/dead-letter, central alert 1405, zero/empty/slow tests and Kuma Up/Down records. Mixed local/historical proof and derived monitoring figure, not complete fresh UI coverage. |
| Deployment, cost and governance | 15 | 12–14 | HTTPS, public smoke, clean exports, access controls and dated TCO. Single-host restore incomplete, billing incomplete, private DM still user action. |
| Quality and documentation | 10 | 8–9 | Descriptive workflows, notes, guides and evidence. Latest docs refreshed and business traceability added. Some image gaps remain. |

Score can fall below this range if URLs/auth fail during marking, the instance stops, required evidence is unreadable, or a secret appears. It can rise only when the assessor accepts the implementation and its evidence. Do not represent this estimate as an awarded mark or guarantee.

## Highest-value remaining checks

1. Send private access instructions directly to the instructor and keep VPS running until assessment is finished.
2. Prioritise missing rubric screenshots over cosmetic slides. Never manufacture execution screenshots or call a derived monitoring diagram a Kuma UI capture.
3. Obtain complete provider token usage before claiming actual LLM cost. Existing completionTokens=0 estimates do not prove output was free.
4. Rehearse the saved Finance and WF5 results, and explain the actual reverse-label Finance decisions correctly.

Presentation pack: [demo guide](../presentation/README.md), [BRD](01-brd-process-map.md), [PRD](12-prd-milestone.md), [evidence map](09-requirement-evidence-map.md).
