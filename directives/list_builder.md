# Directive: List Builder

## Goal
SOURCE the largest possible list of qualified companies matching an ICP/campaign target definition — not enrich an existing list (that's `enrich_leads.md`). This is the missing step between defining who to target (`icp_modeling.md`, or a campaign's "List Filters" from `campaign-strategy`) and pulling contacts/emails for them (`enrich_leads.md`). Consumes an ICP one-liner + seed companies; produces a deduped CSV of qualified company domains ready to hand to `enrich_leads.md`.

## Position in the pipeline
`deep_market_research.md` → `tam_mapping.md` → `icp_modeling.md` / `campaign-strategy` (defines WHO) → **`list_builder.md` (finds the companies — this directive)** → `enrich_leads.md` (finds the people + emails at those companies) → `outbound_campaign.md` (sends).

The `gtm-kickoff` skill runs this directive as Step 9 for a new client, scoped to the ICP Profile YAML the client selected during `icp_modeling.md`'s own selection gate (its Process steps 10-11).

## Inputs
Gather all of these up front in one message (matches the source skill's intake brief). If an `icp_profile_yaml` exists (produced by `icp_modeling.md`), it supplies #3-6 directly — read it first and only ask the client to fill gaps, don't re-interview from scratch:
1. `client_company` — name of the client running the campaign
2. `target_list_size` — how many qualified companies the client actually wants (e.g. 500, 2,000). **Ask this explicitly — never default to sweeping the full TAM.** If the client genuinely wants the largest possible list, they can say so ("as many as qualify" / "full TAM") — that's still supported, just no longer assumed.
3. `seeds` — ~10 known-good companies (existing customers are best). If none given, derive candidates from `icp_modeling`/`campaign-strategy` output and confirm with the user before sourcing.
4. `icp_one_liner` — one-sentence ICP definition + explicit disqualifiers (what looks close but is NOT a fit). From `icp_profile_yaml`: `persona.primary_title` + `selected_from.segment` for the one-liner; `hard_filters.industries_out`/`hard_filters.excluded_domains` for disqualifiers.
5. `bands` — headcount range, revenue floor, founded-date range, etc. (applied as hard filters at pull time). From `icp_profile_yaml`: `hard_filters.headcount_min`/`headcount_max`. Note `soft_preferences.revenue_band` is explicitly *not* a hard filter per the ICP Profile's own hard/soft split — don't silently promote it to a `bands` pre-filter.
6. `geography`. From `icp_profile_yaml`: `hard_filters.countries`/`hard_filters.states`.
7. `target_titles` — for context/handoff to `enrich_leads.md`; this directive sources companies, not contacts. From `icp_profile_yaml`: `persona.primary_title` + `persona.title_synonyms`.
8. `destination` — `csv` (default) / `xlsx` / Notion database (ask which; can be more than one)
9. `exclusions` — optional CSV/list of domains to skip (e.g. existing customers, active sequences). Do not dedupe against the sending platform here — that's handled at upload time in `outbound_campaign.md`.

## Tools
- **Scripts:** `execution/prospeo_search.py` (tertiary company sourcing via Prospeo's `/search-company` endpoint — see `skills/prospeo-search-api/SKILL.md` for the filter schema reference), `execution/csv_tools.py` (dedupe by domain, merge sweep results, maintain the judged-domain registry)
- **Skills:** `xlsx` (if destination includes a spreadsheet deliverable)
- **MCP:** Clay (primary company discovery/sourcing via Claygent — see `campaign-strategy`'s Sourcing vs. Enriching section), GetLeads (secondary company discovery — fills the gap between what Clay finds and what's still missing before falling through to Prospeo)

**Provider waterfall (in order):**
1. **Clay** — primary company search/discovery.
2. **GetLeads** — sweep for companies Clay's pull didn't surface (same `bands`/`geography`/industry-and-keyword logic, applied as a second independent source rather than a refinement of Clay's results).
3. **Prospeo** (`execution/prospeo_search.py --mode company`) — final pass for whatever's still missing after Clay + GetLeads. Also usable later via `--mode person` for contact pulls in `enrich_leads.md`.

Each provider's pull gets deduped by domain against what the prior providers already found — a company only needs to be discovered once; the point of running all three is coverage, not confirmation.

## Scope note vs. the original source skill
This directive is adapted from an external "list-builder" meta-skill built around a dedicated Node/TypeScript pipeline (Prospeo/GetLeads/Blitz providers, a GPT-5-nano scoring script, a Postgres cross-run dedup registry). This repo doesn't have that TS pipeline, but as of the Clay/GetLeads/Prospeo waterfall adopted here, the actual **provider set now matches the source skill's Phase 1 discovery sources** (Prospeo + GetLeads), just without Blitz and without the TS tooling around them. The **philosophy is preserved throughout** (exhaustive sweep, snowball until dry, never cap contacts, validate before sending) and the **mechanics are rebuilt** on this repo's actual tools:
- No dedicated scoring script → **Claude itself judges each company** against the ICP one-liner, in batches, rather than an automated nano-model pass. This means qualification throughput is bounded by how many companies Claude can reasonably review per batch — check with the user before sourcing runs likely to produce more than a few hundred candidates.
- No Postgres registry → **a checkpoint CSV** (`Clients/{client_company}/.tmp/{client_company}_list_builder_judged.csv`) plays the same role: append-only record of domain → verdict, checked before re-judging a domain in a later sweep or snowball round.
- No MillionVerifier or equivalent bulk email-validation integration exists in this repo. This directive stops at qualified **companies** — email validation happens downstream in `enrich_leads.md`, which itself has no dedicated verifier either (open gap — flag to the user rather than skipping validation silently; see Edge Cases).
- Prospeo is wired in directly as `execution/prospeo_search.py` (a REST script against Prospeo's documented API) rather than via MCP, since no Prospeo MCP server exists. Clay and GetLeads are both MCP integrations — connect them via `claude mcp` / connector settings before running this directive; there is no script fallback for either.

## The exhaustive-sweep principle
Recall first, precision is Claude's job at the qualify step — but recall is now scoped to `target_list_size`, not to the full TAM by default. If the client gave a specific number, size sweeps and snowball rounds toward reaching it (with headroom for qualify drop-off — pull roughly 2-4x `target_list_size` before qualifying, adjust based on the observed fit rate) rather than exhaustively sweeping every industry/keyword regardless of how far past target that goes. Only when `target_list_size` is explicitly "full TAM"/uncapped does the below apply without a ceiling. Applied at this repo's scale:
1. If even one confirmed-fit company carries an industry/category tag, treat that as a signal to pull more of that industry (within `bands` + `geography`) via **all three providers**, not just a keyword-narrowed subset from whichever one you started with.
2. Every discriminative keyword/phrase found on confirmed fits gets queried across Clay, GetLeads, and Prospeo (`prospeo_search.py --mode company` with a `keywords`/`company_industry` filter) — the seed's industry and adjacent ones. Prefer multi-word phrases ("medical group" over "medical" or "group" alone). When unsure whether a term is discriminative, include it and let the qualify step sort it out.
3. The only hard pre-filters at pull time are `bands` and `geography`. Everything else is decided by Claude reading the company's description/homepage against `icp_one_liner`.
4. Score everything pulled — never sample. If volume makes that impractical, that's the signal to narrow `bands`/`geography` with the user, not to silently sample.
5. **Cost/scale gate:** confirm with the user before any sweep likely to pull more than ~50 companies through Clay in one go (per this repo's standing batch-confirmation rule); Prospeo is ~1 credit per search request regardless of result count, so a wide `prospeo_search.py --all-pages` pull is cheap per-call but still confirm before running many distinct filter sweeps in one session.

## Process

1. **Intake.** Collect all Inputs above in one message.

2. **Seed research.** For each seed, use Clay (company enrichment) to pull its industry/category tags, headcount, and any discriminative keywords from its description. This grounds the sweep — don't skip it even with only a few seeds.

3. **Discovery sweep — the Clay → GetLeads → Prospeo waterfall.** Run all three, in order, and don't stop at the first one that returns results — coverage comes from running all three, not from treating them as fallbacks of last resort:
   - **Clay company search** — primary source. Use the industry tags and keyword list derived from seeds, filtered only by `bands` + `geography`.
   - **GetLeads** — same industry tags/keywords/`bands`/`geography`, run as an independent second sweep via its MCP tools. Treat whatever it surfaces that Clay didn't as net-new candidates, not a cross-check of Clay's results.
   - **Prospeo** (`execution/prospeo_search.py --mode company --filters '...'`) — final sweep for whatever's still missing after Clay + GetLeads, using the same industry/keyword/`bands`/`geography` filters translated into Prospeo's filter schema (see `skills/prospeo-search-api/SKILL.md`).
   Dedupe the combined pull by domain using `execution/csv_tools.py`; write the merged candidate set to `Clients/{client_company}/.tmp/{client_company}_list_builder_candidates.csv` (create `Clients/{client_company}/` first if it doesn't exist).

4. **Qualify.** For each candidate not already in the judged-domain checkpoint, Claude scores it against `icp_one_liner` + disqualifiers using the data pulled in step 3 (description, headcount, category). For anything ambiguous, spot-check the live homepage via `execution/spider_scrape.py --mode scrape` before deciding — company data can be stale. Append every verdict (domain, fit/no-fit, reason) to `Clients/{client_company}/.tmp/{client_company}_list_builder_judged.csv` — this is the cross-run registry; check it before re-judging a domain in a later step.

5. **Sample checkpoint (hard stop).** Before running the full-scale sweep or any snowball round, qualify only enough of step 3's candidates to reach ~100 qualified companies (or all of them, if the first-pass pull produced fewer than 100). Share that ~100-row sample (domain, company name, why it qualified) with the user and **stop — do not proceed to the full sweep or snowball until the user explicitly approves.** This is a one-time gate per list-building run, not per snowball round: once approved, later snowball rounds (step 6) don't re-trigger it.

6. **Snowball.** Every newly confirmed fit becomes a new seed: re-derive industry tags + keywords from the enlarged seed set, sweep the delta (step 3) against candidates not already in the judged registry, qualify (step 4). Repeat. **Stop when either condition hits first:** a round adds less than 2-3% net-new qualified companies (the coverage-convergence stop), or the qualified count reaches `target_list_size`. Record each round's net-new count so the convergence — or the target being hit — can be shown to the client as proof of coverage. If `target_list_size` is "full TAM"/uncapped, only the convergence stop applies.

7. **Checkpoint + summarize.** Save the qualified company list (domain, company name, why it qualified) to `Clients/{client_company}/.tmp/{client_company}_list_builder_qualified.csv` — this is the file `enrich_leads.md` takes as `input_csv` next.

8. **Deliver.** Per `destination`: default is the qualified CSV as-is; if `xlsx` was requested, produce it via `/xlsx`; if Notion was requested, push a database via the Notion MCP (this also serves as the closest available equivalent to a live progress view, since this repo has no Google Sheets MCP).

## Hard rules
1. Within a sweep you do run, never cap how many companies get pulled for the sake of speed — narrow `bands`/`geography` with the user instead if a single sweep's volume is a real problem. Whether to run further sweeps/snowball rounds at all is governed by `target_list_size` (step 2), not by this rule.
2. Never skip the qualify step to save time — an unscored company doesn't belong in the deliverable.
3. Save what was actually found, not just a pass/fail — the `reason` column in the judged registry is what makes a rejected sweep auditable later.
4. This directive ends at qualified companies. Do not attempt contact/email pulls here — hand off to `enrich_leads.md`.
5. Never skip the step 5 sample checkpoint — the full sweep and every snowball round wait for explicit user approval of the ~100-row sample first.

## Outputs
- `Clients/{client_company}/.tmp/{client_company}_list_builder_candidates.csv` — raw deduped pull, pre-qualification (intermediate)
- `Clients/{client_company}/.tmp/{client_company}_list_builder_judged.csv` — append-only domain → verdict registry (intermediate, persists across snowball rounds and future runs)
- `Clients/{client_company}/.tmp/{client_company}_list_builder_qualified.csv` — final qualified company list, input to `enrich_leads.md`
- `Clients/{client_company}/deliverables/{client_company}_List_Builder.xlsx` (optional, if requested)
- Chat summary: candidates pulled, qualified count, snowball rounds run + convergence, next step (`enrich_leads.md` with the qualified CSV)

## Edge Cases
- **No seeds available:** derive candidates from `icp_modeling`/`campaign-strategy` output and confirm the derived seed list with the user before sourcing — don't invent seeds from nothing.
- **Sweep volume exceeds what Claude can reasonably qualify in-session:** stop and ask the user to narrow `bands`/`geography` rather than silently sampling or skipping the qualify step.
- **No email-validation integration exists in this repo:** this directive never reaches emails, but flag to the user that `enrich_leads.md` downstream also has no bulk verifier wired in — provider-reported verified/valid status is not the same as third-party validation. Don't claim an email is send-ready based on provider status alone.
- **Candidate already in the judged registry from a prior run:** don't re-judge it — reuse the stored verdict, which is the entire point of the checkpoint CSV.
- **Clay credits low:** check `get-credits-available` before a large sweep, same as `enrich_leads.md`.
- **Client has almost no seeds and a very broad ICP:** report that honestly — a wide-open sweep with weak seed grounding will produce a low-precision candidate set; say so rather than presenting it as exhaustive coverage.
