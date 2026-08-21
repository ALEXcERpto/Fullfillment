# Directive: TAM Mapping

## Goal
Turn market research on a client company into a ranked, segmented Total Addressable Market map — every qualifying industry/sub-industry segment, sized and scored, so sales/GTM can prioritize where to spend effort. This directive consumes the output of `deep_market_research.md` (or equivalent pasted research); it does not do company-level research itself.

## Inputs
- `client_company` — name of the client
- `market_research_input` — path to prior research (default: `Clients/{client_company}/.tmp/{client_company}_market_research_raw.md`, produced by `deep_market_research.md`) OR pasted research text supplied directly in the prompt
- `known_segments` — candidate industry segments the user already suspects (optional — used as a starting list, still validated)
- `output_format` — `xlsx` (default — this is inherently tabular/rankable data), `docx`, or `markdown`

## Tools
- **Scripts:** `execution/exa_search.py` (NAICS code lookup, segment company-count/market-size validation, industry-specific pain-point research), `execution/spider_scrape.py` (only if a segment needs deeper research an Exa search doesn't resolve — e.g. an industry association page)
- **Skills:** `xlsx` (default deliverable — segment table + scoring matrix + opportunity sizing, ideally as separate tabs), `docx`/`pdf` if user wants a narrative report instead
- **MCP:** Clay optional for validating company counts in a segment if available

## Process

1. **Ingest research.** Read `market_research_input`. If the file doesn't exist and nothing was pasted, tell the user: either run `deep_market_research.md` first, or paste the research directly. Don't invent a market analysis from scratch here — this directive segments, it doesn't research the client.

2. **Brainstorm candidate segments.** From the client's ICP signals, existing customer base, case studies, and competitor customer base (all in the research input) plus any `known_segments`, list candidate industry/sub-industry segments that could plausibly buy. Cast a genuinely wide net — the validation requirement is a minimum of 15 segments, but don't pad with irrelevant industries just to hit the number; if the client's ICP is narrow, say so rather than faking breadth.

3. **Validate and code each segment.** For each candidate, use `exa_search.py` to confirm it's a real, identifiable market and find its NAICS code(s) — a segment can span more than one 6-digit code; list all that apply rather than forcing a single code. Batch/cluster these searches; don't burn a separate deep search per segment for basic validation.

4. **Segment overview table.** For every qualifying segment, capture:
   - Segment Name & NAICS code(s)
   - Market size: total companies in segment + estimated revenue potential (cite source; mark clearly as estimate if no hard figure exists)
   - Adoption readiness: early adopter / mainstream / laggard
   - Budget authority: typical budget range for solutions in the client's category
   - Decision timeline: average evaluation + implementation cycle

5. **Segment-specific analysis.** For each segment, using the market research input plus targeted search only where a real gap exists:
   - Primary business challenges / pain points
   - Current solution landscape (what they use today)
   - Buying triggers (events that create urgency)
   - Success metrics (how they measure a solution's effectiveness)
   - Compliance requirements affecting the buying decision
   - Technology/digital-transformation maturity

6. **Score and rank.** Score every segment 1-10 on each of:
   - Market size & growth potential
   - Solution fit & competitive advantage
   - Sales cycle efficiency
   - Average deal value
   - Market education required (lower education need = higher score)
   Show the reasoning behind each score, not just the number — a bare 7/10 isn't actionable. Sum (or clearly-weighted-sum) into a total opportunity score and rank all segments by it.

7. **Opportunity sizing for the top 10.** For the top 10 ranked segments, estimate: number of qualified companies, average potential deal size, market penetration timeline, and revenue opportunity over 24 months. Label estimates as estimates.

8. **Checkpoint.** Save raw working notes to `Clients/{client_company}/.tmp/{client_company}_tam_map_raw.md` as you go — create `Clients/{client_company}/` first if it doesn't exist.

9. **Deliverable.** Default to `/xlsx` with tabs: `Segment Overview`, `Scoring Matrix`, `Top 10 Opportunity Sizing`, `Segment Detail`, saved to `Clients/{client_company}/deliverables/{client_company}_TAM_Map.xlsx`. If `output_format` is `docx`/`markdown`, produce the same content as a ranked narrative report instead, same directory.

## Validation Requirements
Before calling this done, confirm:
- [ ] Minimum 15 industry segments identified (or an explicit note explaining why the client's real addressable market is narrower)
- [ ] NAICS code(s) provided for every segment
- [ ] Market sizing data included for every segment (or explicitly flagged as unavailable)
- [ ] Prioritization rationale documented per segment, not just a bare score
- [ ] Success metrics defined per segment

## Outputs
- `Clients/{client_company}/.tmp/{client_company}_tam_map_raw.md` — raw working notes (intermediate)
- `Clients/{client_company}/deliverables/{client_company}_TAM_Map.xlsx` (or `.docx`/`.md`) — final deliverable
- Chat summary: top 5 ranked segments with one-line reasoning each

## Edge Cases
- **No prior research available:** don't fabricate a market analysis to fill the gap — ask the user to run `deep_market_research.md` first or paste research inline.
- **Cost control:** segment validation searches add up fast at 15+ segments. Budget ~15-20 Exa searches total (~$0.15-0.20) by batching/clustering similar segments rather than one-off deep dives per segment; check with the user before exceeding that.
- **Narrow ICP:** if the client genuinely only serves a handful of verticals, report that honestly with fewer, well-justified segments rather than padding to 15 with irrelevant industries.
- **No hard market-size data for a segment:** use the best available estimate range, cite the source, and label it as an estimate — never present a guess as a hard number.
- **Segment spans multiple NAICS codes:** list all applicable codes rather than forcing a single one.
