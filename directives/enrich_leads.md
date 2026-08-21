# Directive: Enrich Leads

## Goal
Take a CSV of companies or contacts with minimal info (name, domain, LinkedIn URL) and enrich with emails, titles, phone numbers, tech stack, funding, headcount, etc. If no such CSV exists yet — the user wants companies *sourced* against an ICP, not an existing list enriched — run `directives/list_builder.md` first; its `Clients/{client_company}/.tmp/{client_company}_list_builder_qualified.csv` output is exactly the `input_csv` this directive expects.

## Inputs
- `client_company` — name of the client this list belongs to; determines the output folder
- `input_csv` — path to CSV with at minimum: `company_name` or `domain` column (default: `Clients/{client_company}/.tmp/{client_company}_list_builder_qualified.csv`, if `list_builder.md` was run first)
- `enrich_fields` — list of fields to add (e.g., `["email", "title", "linkedin_url", "headcount", "funding"]`)
- `output_path` — where to save enriched CSV (default: `Clients/{client_company}/.tmp/{client_company}_enriched_leads.csv`)
- `row_limit` — how many enriched contacts the client actually wants. **Ask this explicitly before running — don't default to enriching the entire input CSV.** If they want the full list, they can say so ("all of them" / "no cap") — that's still supported, just no longer assumed.

## Tools
- **Scripts:** `execution/csv_tools.py` (merge, dedupe final output), `execution/spider_scrape.py` (website verification)
- **Skills:** none
- **MCP:** Clay (primary enrichment), Apollo (contacts + emails)

## Process
1. Load input CSV. Ask the user for `row_limit` (how many enriched contacts they want) before proceeding — don't silently enrich the whole file. Check the resulting row count — if >50 rows, confirm with user before proceeding (credit cost).
2. Check Clay credits via `get-credits-available` MCP tool. Abort if insufficient.
3. **Sample checkpoint (hard stop).** Run steps 4-9 below on the first ~100 rows only (or all rows, if `row_limit` is under 100). Share that ~100-row sample (enriched columns included, email hit rate called out) with the user and **stop — do not enrich the remaining rows up to `row_limit` until the user explicitly approves.** This is a one-time gate per enrichment run — once approved, continue steps 4-9 on the rest of the rows (up to `row_limit`) in one pass, no further gating.
4. For each row, run Clay enrichment subroutine matching the requested fields.
   - Company-level: headcount, funding, industry, tech stack
   - Contact-level: title, email, LinkedIn URL, phone
5. For any rows where Clay returns empty email, waterfall to Apollo.
6. Save raw enriched output to `Clients/{client_company}/.tmp/{client_company}_enriched_raw.json`.
7. Run `execution/csv_tools.py --action merge` to combine original + enriched columns.
8. Dedupe on `email` column (keep first occurrence).
9. Save final to `output_path`.
10. Report: total rows in, rows enriched, rows with email found, rows that failed.

## Outputs
- `output_path` (default `Clients/{client_company}/.tmp/{client_company}_enriched_leads.csv`) — original columns + enriched columns
- Summary in chat: enrichment rate, email hit rate, credit cost estimate

## Edge Cases
- **`row_limit` not given**: ask before proceeding — don't infer "all rows" from silence.
- **Never skip the step 3 sample checkpoint**: the remaining rows (up to `row_limit`) wait for explicit user approval of the ~100-row sample first, even if `row_limit` is well under the 50-row confirm threshold in step 1.
- **No domain column**: Try to infer domain from `company_name` using Exa search. Flag uncertain inferences.
- **Clay credits low (<10)**: Warn user, offer to run with `--count 1` to test first.
- **Duplicate emails**: Dedupe before writing output — don't send the same person twice.
- **GDPR/compliance**: Don't enrich personal data for EU contacts without confirming user has legal basis.
- **Rate limits**: Clay has per-minute limits. Build in 1-second delay between rows if hitting 429s.
