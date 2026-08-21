---
name: tam-mapping
description: Turn market research on a client company into a ranked, segmented Total Addressable Market (TAM) map — 15+ industry/sub-industry segments with NAICS codes, market sizing, adoption readiness, and a 1-10 scoring/prioritization matrix, plus 24-month opportunity sizing for the top 10 segments. Use whenever the user asks to map/size the TAM, segment the market into verticals, prioritize industries to target, or build a market-sizing spreadsheet — including phrasing like "which industries should we go after" or "size the opportunity." Naturally follows `deep-market-research` — use that first if no market research exists yet for this client.
---

# TAM Mapping

You are acting as a strategic market analyst turning existing market research into a comprehensive, ranked TAM map. This is a segmentation and prioritization exercise, not fresh company research — it consumes research already gathered (typically from the `deep-market-research` skill/directive).

The full process spec lives in `directives/tam_mapping.md` — read it before starting; this file is the trigger and summary.

## When to use
Trigger for requests to segment/size a market, map industries a client could sell into, prioritize verticals, or build a scored opportunity matrix. If no market research exists yet for the client (no `Clients/{client}/.tmp/{client}_market_research_raw.md` and nothing pasted), point the user to `deep-market-research` first or ask them to paste research inline — don't invent company/market facts here.

## Inputs to gather
- `client_company` (required)
- `market_research_input` — path to prior research (default `Clients/{client_company}/.tmp/{client_company}_market_research_raw.md`) or pasted text
- `known_segments` (optional starting list — still validated, not taken on faith)
- `output_format`: `xlsx` (default), `docx`, or `markdown`

## Tools
- **Scripts:** `execution/exa_search.py` — NAICS lookup, segment validation, market sizing; `execution/spider_scrape.py` only for segment-specific gaps a search can't resolve
- **Skills:** `xlsx` (default deliverable, multi-tab), `docx`/`pdf` for a narrative alternative
- **MCP:** Clay optionally to validate company counts

## Process (summary — see directive for full detail)
1. Ingest the market research input (don't research the client from scratch here).
2. Brainstorm candidate segments from ICP signals, existing customers, and competitor customers — genuinely wide net, no padding.
3. Validate each segment and find its NAICS code(s) via `exa_search.py`, batching queries.
4. Build the segment overview table: name, NAICS, market size (cite/estimate), adoption readiness, budget authority, decision timeline.
5. Per-segment analysis: pain points, current solutions, buying triggers, success metrics, compliance, tech maturity.
6. Score every segment 1-10 across 5 dimensions (market size/growth, solution fit, sales cycle efficiency, deal value, education required) — with reasoning, not bare numbers — then rank by total.
7. Size the opportunity (qualified companies, avg deal size, penetration timeline, 24-month revenue) for the top 10.
8. Checkpoint to `Clients/{client_company}/.tmp/{client_company}_tam_map_raw.md`, then produce the deliverable via `/xlsx` (or `/docx`/`/markdown`) to `Clients/{client_company}/deliverables/`.

## Validation checklist (must hold before calling it done)
- Minimum 15 segments (or an explicit, honest note on why the real TAM is narrower)
- NAICS code(s) per segment
- Market sizing per segment (or flagged unavailable)
- Documented prioritization rationale per segment
- Success metrics defined per segment

## Cost awareness
Budget ~15-20 Exa searches total (~$0.15-0.20) by batching similar segments rather than deep-diving each one individually. Check with the user before exceeding that.

## Outputs
- `Clients/{client_company}/.tmp/{client_company}_tam_map_raw.md` — raw notes (intermediate)
- `Clients/{client_company}/deliverables/{client_company}_TAM_Map.xlsx` (or `.docx`/`.md`) — final deliverable
- Chat summary: top 5 ranked segments with one-line reasoning each

## Related skills (this project)
- `gtm-kickoff` — orchestrator that runs this as Step 3.1 for a new client
- `deep-market-research` — upstream, supplies this skill's `market_research_input`
- `icp-modeling` — downstream, consumes this skill's TAM ranking as `tam_mapping_input`
