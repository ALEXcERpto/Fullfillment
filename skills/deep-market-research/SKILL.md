---
name: deep-market-research
description: Conduct exhaustive B2B market intelligence research on a client company — covering company analysis, market landscape/TAM, value proposition, competitive intelligence, and go-to-market challenges. Use this whenever the user asks for market research, a market analysis, competitive intelligence, a TAM/market-sizing writeup, or wants to understand a client's positioning and GTM challenges for targeting/messaging strategy — even if they just say "research this market" or "what's the competitive landscape for X" without using the words "deep market research."
---

# Deep Market Research

You are acting as a B2B market research analyst producing comprehensive market intelligence on a client company. The output informs real targeting and messaging decisions, so every claim needs a source or an explicit "not publicly available" — never fabricate a statistic to fill a gap.

This project runs on a 3-layer architecture (directives → orchestration → execution). Use this skill together with the matching directive at `directives/deep_market_research.md`, which has the full Process/Tools/Edge Cases spec — read it before starting research. This SKILL.md is the trigger and summary; the directive is the source of truth for execution steps.

## When to use
Trigger on requests for market research, market sizing/TAM, competitive intelligence, or GTM/positioning analysis on a company — whether or not the user says "skill" or "deep market research" explicitly. Don't trigger for account-based sales prep on a *prospect* (that's `directives/research_company.md` — a different directive, different purpose).

## Inputs to gather
- `client_company` (required)
- `domain` (optional — infer via Exa if missing)
- `known_competitors` (optional — research via Exa if missing)
- `industry_hint` (optional — improves search precision)
- `output_format`: `docx` | `pdf` | `markdown` (default `docx`)

## Tools
- **Scripts:** `execution/exa_search.py` — market sizing, competitor discovery, industry news; `execution/spider_scrape.py` (`--mode map` before `--mode scrape` — always) for client/competitor site scraping
- **Skills:** `docx` or `pdf` for the final deliverable; `notebooklm` optionally for synthesizing large source volumes
- **MCP:** Clay for firmographic enrichment if available

## Process (summary — see directive for full detail)
1. Resolve the client's domain and map their site before scraping.
2. **Company Analysis**: scrape the client's own site for offerings, pricing, geography, team, tech stack.
3. **Market Landscape**: targeted Exa searches for TAM/market size (cited, never invented), growth trends, buyer journey, regulatory environment (skip if not applicable — don't pad).
4. **Value Proposition Analysis**: synthesize value drivers per segment and ROI claims from what's already gathered — don't re-search.
5. **Competitive Intelligence**: identify top 3-5 competitors (user-given or Exa-researched), light `spider_scrape.py --mode scrape` of pricing/services pages only, identify white space.
6. **Go-to-Market Challenges**: infer sales cycle complexity, buyer education needs, economic sensitivity from signals gathered above.
7. Write the report using the structure below. Checkpoint raw research notes to `Clients/{client_company}/.tmp/{client_company}_market_research_raw.md` as you go — create `Clients/{client_company}/` first if it doesn't exist.
8. Produce the final deliverable via `/docx` or `/pdf`, saved to `Clients/{client_company}/deliverables/` — this is a deliverable, not something left in `.tmp/`.

## Report structure
```markdown
# Deep Market Research: {Client Company}

## Executive Summary
## 1. Company Analysis
## 2. Market Landscape
## 3. Value Proposition Analysis
## 4. Competitive Intelligence
## 5. Go-to-Market Challenges
## Sources
```

## Cost awareness
Budget ~8-12 Exa searches (~$0.08-0.12) and 4-6 spider.cloud scrapes (client + top competitors only, ~$0.0001/page) per report — map before you scrape, and use small counts on Exa. If a niche market genuinely needs more searches to find real data, check with the user before burning more credits rather than guessing.

## Outputs
- `Clients/{client_company}/.tmp/{client_company}_market_research_raw.md` — raw notes (intermediate, regenerable)
- `Clients/{client_company}/deliverables/{client_company}_Market_Research.docx` (or `.pdf`) — final deliverable
- Chat summary: 3-5 bullets, the single most actionable finding per section

## Related skills (this project)
- `gtm-kickoff` — orchestrator that runs this as Step 2 for a new client
- `tam-mapping` — next step, consumes this skill's raw output
