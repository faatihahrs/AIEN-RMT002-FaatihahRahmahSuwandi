# H8Mart presentation and hands-on walkthrough

Owner: Faatihah Rahmah Suwandi. Updated 10 December 2026. An editable 18-slide deck with speaker notes accompanies this guide in the Codex presentation viewer. Use its **Download / Export → PowerPoint (.pptx)** option for offline presenting. The deck is personal working material; assessment source remains the public milestone folder.

The [P3W3D3 hands-on guide](https://github.com/H8-AIEN/hol_phase3_week3_day3/) says the mapping pattern applies directly to milestone doc 01 and that the W3D4 presentation is not graded. This pack applies the method to H8Mart rather than building a separate warranty-claim workflow.

## Files to open first

- [BRD, coded maps and translation](../docs/01-brd-process-map.md).
- [PRD and acceptance criteria](../docs/12-prd-milestone.md).
- [Editable draw.io process maps](../docs/process-maps/h8mart-business-process.drawio), plus PNG/SVG files in the same folder. The compact figures group process codes. Full coded flow appears in the BRD Mermaid blocks and traceability table.
- [Speaker notes](speaker-notes.md) and [slide content](slide-outline.json).
- [Provisional rubric review](../docs/13-rubric-review.md). The 80–90 estimate is conditional, not an awarded mark.

## Hands-on applied directly to the milestone

| Lab step | What you do for H8Mart | Deliverable already prepared |
| --- | --- | --- |
| 1. Extract requirements | Read case problems and distinguish sourced rule, participant policy and unknown fact | BRD section 1, nine rows with sources |
| 2. Draw as-is | Explain who manually checks stock, payment and merchant facts | BRD section 2 and as-is PNG |
| 3. Translate | Select one code and point to its exact n8n node and reason | Sections 3–4, traceability.json |
| 4. Preserve human work | Explain Finance F3, CS A4 and Ops E1 | Section 5, orange diagram steps |
| 5. Draw to-be | Follow decisions and exception paths through implemented workflows | Section 6, to-be PNG and editable diagrams |
| 6. Playback | Read unresolved business questions and explain how answers change the design | Section 7, no fabricated stakeholder approval |
| 7. Verify the build | Open an existing execution and receipt matching an acceptance criterion | PRD FR01–FR09 and existing evidence |

To edit the maps: open diagrams.net, **Open Existing Diagram → Device**, select `h8mart-business-process.drawio`, choose a page, edit a label and save a copy. For the full coded process use the Mermaid blocks in BRD. Keep code, table and node names consistent. Editing a diagram does not change the deployed workflow.

## Demo sequence, 8–10 minutes

1. **Business problem, 1 minute:** explain how stale stock, manual compensation and manual data lookup create risk. State that the case is fictional and all payments are mock.
2. **Maps and decisions, 2 minutes:** show as-is, then stock/order to-be. Point to F3 and A4 as human steps and A2 as AI. Choose one translation row and show its workflow node.
3. **Stock and order evidence, 1 minute:** open saved runs 321/322 in Console stock summary. Explain 11/12 valid shops and 205 unique keys. Show saved accepted/409/503 results rather than changing stock to manufacture a rejection.
4. **Merchant, 1–2 minutes:** in the **private AIEN-FRS bot chat**, ask `Kenapa order saya banyak batal kemarin?` if a fresh read-only answer is desired. Expect M003 facts for 2026-12-02. For a ticket demonstration, prefer saved CS evidence instead of generating duplicate tickets. Never put assessment tokens into messages.
5. **Finance, 1 minute:** show saved rows and actual Telegram decisions. Fixture APPROVE was declined. Fixture DECLINE was approved, refund Rp100001 RF-00002. Do not click old payment buttons or rerun compensation merely for the presentation.
6. **Reliability, 1 minute:** open saved WF5 execution 1405 and Console notification 4. Source 1404 intentionally failed. Show the actual Ops screenshot with matching business key.
7. **Limits and next steps, 1 minute:** explain intentional schedule freeze, partial monitoring UI proof, prompt-only usage estimates, no real checkout/reservation and stakeholder playback still needed.

## Tabs and evidence to prepare

- [VPS Console](https://h8mart-aien2frs.duckdns.org/console), with your private Basic Auth login already entered. Do not display the password file or Settings token during screen sharing.
- [WF5 execution 1405](https://h8mart-aien2frs.duckdns.org/workflow/u45u6fvoRfmuOlYh/executions/1405).
- Private bot chat, Finance group saved decisions, and Ops controlled alert.
- [VPS screenshot gallery](../evidence/VPS-SCREENSHOT-GALLERY.md) as an honest fallback. Say when an image is saved evidence rather than a live result.

Keep schedules disabled and required webhooks published. Keep the instance running through marking. An unavailable URL cannot be replaced with a claim that the saved screenshot is live. No extra payment or database migration is required for this presentation.

## Questions you should be ready to answer

**Why AI only here?** Rules compare stock and money deterministically. AI handles varied natural-language questions using read-only scoped facts.

**What does idempotency prove?** Tested equivalent repeats reuse saved results without additional provider calls. The mock loses in-memory provider state on restart, so uncertain results require ledger/provider review.

**Why 11 out of 12 shops?** M009 deliberately fails. The design continues other merchants and blocks unconfirmed stock instead of claiming full success.

**Why Kuma Down?** The push monitor stops receiving heartbeats after intentional schedule freeze. Saved history contains both Up and Down. This is not proof of uninterrupted uptime.

**Has the business validated ROI?** No. Time, wage and volume are dated planning assumptions. Actual handling time and complete model billing must be collected before claiming realised savings.

**Does chat place an order?** No. The assistant can explain confirmed stock and make a CS ticket. It does not reserve inventory, create checkout or approve a refund.
