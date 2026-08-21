# Directive: Deep Market Research

## Goal
Produce an exhaustive B2B market intelligence analysis for a client company — covering the company itself, its market landscape, value proposition, competitive set, and go-to-market challenges — with quantifiable, sourced insights that can directly inform targeting and messaging strategy. This is not an account-based sales dossier (see `research_company.md` for that); it's market-wide intelligence written from the client's own point of view.

## Inputs
- `client_company` — name of the client
- `domain` — client website (optional, will be inferred if missing)
- `known_competitors` — list of named competitors (optional, will be researched if missing)
- `industry_hint` — vertical/category, if known (optional — improves search precision)
- `output_format` — `docx` | `pdf` | `markdown` (default: `docx`)

## Tools
- **Scripts:** `execution/exa_search.py` (market sizing, competitor discovery, industry news, analyst commentary), `execution/spider_scrape.py` (client + competitor site scraping — `--mode map` before `--mode scrape`)
- **Skills:** `docx` or `pdf` (final deliverable report), `notebooklm` (optional — synthesizing large volumes of source material before writing)
- **MCP:** Clay (firmographic/competitor enrichment if available)

## Process

1. **Resolve the client.** If `domain` missing, run `exa_search.py --query "{client_company} official website" --count 1`. Run `spider_scrape.py --mode map --url {domain}` to see site structure before scraping anything.

2. **Company Analysis.** Scrape (don't guess) the client's own site — `/`, `/about`, `/pricing`, `/services` or `/products`, `/careers` (for team size signals). Extract:
   - Core service offerings and delivery methodology
   - Revenue model and pricing strategy (list price if published; otherwise note "not publicly disclosed")
   - Geographic presence / markets served
   - Team size and structure (careers page, LinkedIn if accessible)
   - Tech stack (BuiltWith-style signals from page source, job postings, case studies)

3. **Market Landscape.** Use `exa_search.py` (2–3 targeted queries, count 3–5 each) for:
   - `"{industry_hint or client_company's category}" market size TAM 2025` — cite the source and year for any figure, never invent a number
   - `"{category}" market growth trends forecast`
   - `"{category}" buyer journey decision process` (or infer from competitor sales pages / analyst content)
   - Regulatory/compliance angle only if the industry is regulated (finance, health, etc.) — skip and note "not applicable" otherwise rather than padding

4. **Value Proposition Analysis.** Synthesize from steps 2–3, don't re-search:
   - Map value drivers to distinct customer segments (don't treat the market as one buyer)
   - Pull any published case studies / testimonials for quantifiable ROI claims — flag unverified claims as such
   - Position against the competitive set (built in step 5)

5. **Competitive Intelligence.**
   - If `known_competitors` given, use those. Otherwise: `exa_search.py --query "{client_company} competitors alternatives" --count 5` and `"{category}" best tools/agencies/providers"` depending on category.
   - For each of the top 3–5 competitors: `spider_scrape.py --mode map` then a light `--mode scrape` of their pricing/services page only — don't do a full site crawl per competitor, that burns credits fast.
   - Identify white space: segments or use cases no competitor is clearly serving.

6. **Go-to-Market Challenges.** Synthesize from all of the above plus targeted search if a gap remains:
   - Sales cycle complexity — infer from pricing transparency (published pricing = shorter cycle signal) and deal-size signals
   - Buyer education needs — infer from how much of competitor content is educational vs. bottom-funnel
   - Economic sensitivity — note if category is discretionary spend vs. essential infra

7. **Write the report.** Use the exact structure below. Every claim needs either a cited source (URL or search result) or an explicit "not publicly available" — no fabricated statistics.

8. Save intermediate research notes to `Clients/{client_company}/.tmp/{client_company}_market_research_raw.md` as you go (checkpoint — don't lose scraped/searched data if the session breaks). Create `Clients/{client_company}/` if it doesn't already exist — check first, since a prior pipeline step (or a pre-existing folder) may have made it already.

9. Produce the final deliverable via `/docx` (or `/pdf`) from the structured markdown, saved to `Clients/{client_company}/deliverables/{client_company}_Market_Research.docx`. This is a deliverable, not an intermediate — do not leave it only in `.tmp/`.

## Report Structure
```markdown
# Deep Market Research: {Client Company}

## Executive Summary
(5-8 bullets — the highest-signal findings across all sections)

## 1. Company Analysis
## 2. Market Landscape
## 3. Value Proposition Analysis
## 4. Competitive Intelligence
## 5. Go-to-Market Challenges

## Sources
(every URL / search query used, so findings are auditable)
```

## Outputs
- `Clients/{client_company}/.tmp/{client_company}_market_research_raw.md` — raw research notes (intermediate)
- `Clients/{client_company}/deliverables/{client_company}_Market_Research.docx` (or `.pdf`) — final deliverable
- Chat summary: 3-5 bullets on the single most actionable finding per section

## Edge Cases
- **Cost control:** Budget ~8-12 Exa searches (~$0.08-0.12) and 4-6 spider.cloud scrapes (client + top competitors only, ~$0.0001/page) per report. If the market is niche and needs materially more searches to find real TAM data, check with the user before continuing rather than guessing at numbers.
- **No published TAM/market-size data:** Don't invent a figure. Report a range from the closest available analyst/industry source and label it as an estimate with its source, or state the gap explicitly.
- **Private company, thin public footprint:** Lean on `spider_scrape.py` (their own site is the best source), case studies, and job postings for signal. Flag data gaps in the report rather than filling them with assumption.
- **Competitor list is stale or user-provided list is wrong category:** Cross-check with a quick `exa_search.py` competitor query before trusting a user-supplied list blindly — flag if search results suggest a different competitive set.
- **Regulatory section not applicable:** Say so in one line rather than padding with generic filler.
