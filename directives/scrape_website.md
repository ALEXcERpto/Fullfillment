# Directive: Scrape Website

## Goal
Extract structured data from one or more URLs. Output a clean CSV or JSON for downstream use (enrichment, analysis, outreach).

## Inputs
- `url` — single URL or list of URLs
- `fields` — what to extract (e.g., company name, pricing, tech stack, team members)
- `output_format` — `csv` or `json` (default: csv)
- `output_path` — where to save in `.tmp/` (e.g., `.tmp/scraped_data.csv`)

## Tools
- **Scripts:** `execution/spider_scrape.py` (`--mode map`, `--mode scrape`)
- **Skills:** none
- **MCP:** none

## Process
1. If URL is a domain root, run `spider_scrape.py --mode map --url {domain}` first to discover pages — cheaper than scraping blind.
2. Identify which specific pages contain the target fields.
3. Run `spider_scrape.py --mode scrape --url {page}` on target pages — returns clean markdown content, not pre-extracted fields. Unlike Firecrawl's schema-based `extract` format, spider.cloud doesn't do structured field extraction itself, so **Claude reads the returned markdown and extracts the target `fields` directly** — this matches how the rest of this repo's directives already handle scraped content (e.g. `deep_market_research.md`).
4. Save raw results to `.tmp/scraped_raw.json`.
5. Parse and normalize the data — remove empty rows, dedupe by URL.
6. Save final output to the specified `output_path`.
7. Report row count and any pages that returned errors.

## Outputs
- `.tmp/{output_path}` — CSV or JSON with extracted fields
- Summary in chat: how many pages scraped, success rate, any failures

## Edge Cases
- **Paywalled/login-required pages**: spider.cloud may still be blocked by these. Inform user and skip.
- **Rate limits**: spider.cloud is ~$0.0001/page — cheap, but if batch > 20 pages, confirm with user first per this repo's standing batch-confirmation rule.
- **Dynamic JS pages**: pass `"request": "browser"` in the scrape request if the page needs JS rendering (spider.cloud's browser-mode request type) — not yet wired into `spider_scrape.py`'s CLI flags; extend the script if this comes up.
- **Large sites**: Map first, then scrape only relevant sub-pages — don't scrape entire domain blindly.
- **Missing fields**: If Claude's read of the scraped markdown can't find a field, note it in output as empty string (not null) so CSV stays clean.
