# Directive: Research Company

## Goal
Build a comprehensive profile on a company for sales prep, competitive analysis, or investment diligence. Output a structured dossier.

## Inputs
- `company_name` — name of the company
- `domain` — company website (optional, will be inferred if missing)
- `depth` — `quick` (5 min) | `deep` (15 min)
- `output_format` — `pdf` | `notion` | `markdown` (default: markdown in `.tmp/`)

## Tools
- **Scripts:** `execution/exa_search.py` (news, funding, competitors), `execution/spider_scrape.py` (website scraping)
- **Skills:** `pdf` (if output_format=pdf), `notebooklm` (for synthesis)
- **MCP:** Clay (company enrichment), Notion (if output_format=notion)

## Process
1. If domain missing, run `exa_search.py --query "{company_name} official website" --count 1` to find it.
2. Run `spider_scrape.py` on `domain/about`, `domain/pricing`, `domain/blog` (`--mode map` first, then `--mode scrape`).
3. Run Clay company enrichment: headcount, funding, tech stack, industry, LinkedIn.
4. Run `exa_search.py` for:
   - Recent news: `"{company_name}" news 2024 2025`
   - Funding: `"{company_name}" funding raise`
   - Competitors: `"{company_name}" competitors alternatives`
5. Synthesize all data into a dossier with sections:
   - Overview (what they do, ICP, positioning)
   - Product (features, pricing if available)
   - Team (founders, key hires)
   - Traction (funding, headcount growth, press)
   - Competitors
   - Open questions / gaps
6. Save to `.tmp/{company_name}_dossier.md`.
7. If `output_format=pdf`: run `/pdf` skill on the markdown.
8. If `output_format=notion`: create Notion page via MCP with the content.

## Outputs
- `.tmp/{company_name}_dossier.md` — raw dossier
- PDF/Notion page if requested
- Summary in chat: key highlights in 3 bullets

## Edge Cases
- **No website**: Use LinkedIn and Exa exclusively. Note limitation in dossier.
- **Stealth company**: May have minimal public info. Flag gaps explicitly.
- **Exa rate/cost**: Each search ~$0.01. Deep mode runs ~5 searches. Total: ~$0.05/company.
- **Outdated info**: Note data freshness — spider.cloud captures today, Exa news may lag 24-48h.
