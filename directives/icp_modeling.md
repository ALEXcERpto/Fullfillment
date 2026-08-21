# Directive: ICP Modeling

## Goal
Turn a TAM map and a client's onboarding form into precision-targeted Ideal Customer Profiles (ICPs): for each top-priority industry segment, the 3 most qualified decision-maker personas, fully profiled (demographic, psychographic, pain points, buying behavior), grouped into Pain-Qualified Segments (PQS) for campaign targeting, and ranked by a prioritization matrix. This directive consumes the outputs of `tam_mapping.md` and a client onboarding form — it does not do fresh company/market research from scratch.

This directive doesn't stop at building personas — it ends with the **client selecting which ICP(s) to actually pursue**, and a structured, machine-usable **ICP Profile** per selection (hard filters vs. soft preferences, adapted from the imported `skills/icp-onboarding/SKILL.md` reference). One selected ICP produces exactly one ICP Profile file; picking multiple ICPs produces multiple profile files, never one merged blob. This profile is what `directives/list_builder.md` actually consumes downstream — it replaces re-reading prose out of the persona narrative every time.

## Inputs
- `client_company` — name of the client
- `tam_mapping_input` — path to prior TAM output (default: `Clients/{client_company}/.tmp/{client_company}_tam_map_raw.md`, produced by `tam_mapping.md`) OR pasted TAM content
- `onboarding_form` — path to the client's onboarding form OR pasted content. **This takes priority over the TAM output whenever the two conflict** — the onboarding form is direct first-party input from the client about who actually buys from them; the TAM output is researched/inferred. If a segment or persona in the onboarding form contradicts the TAM ranking, follow the onboarding form and note the override explicitly.
- `top_segments_count` — how many top-priority segments to build personas for (default: top 3 from the TAM ranking, adjusted by anything the onboarding form states about segment priority)
- `output_format` — `docx` (default, for persona narratives) with an optional companion `xlsx` for the prioritization matrix

## Tools
- **Scripts:** `execution/exa_search.py` — validating typical buyer titles for a segment/category, corroborating pain points, researching buying-behavior patterns where the onboarding form doesn't already cover it; `execution/spider_scrape.py` (only for genuine gaps — e.g. reviewing what content a persona type consumes on G2/Capterra/industry sites)
- **Skills:** `docx` (persona profile deliverable), `xlsx` (optional — prioritization matrix as a sortable table), `notebooklm` optionally for synthesis if source material is large
- **MCP:** Clay optional to sanity-check role/title distribution if available
- **Reference:** `skills/icp-onboarding/SKILL.md` (imported verbatim from the coldoutboundskills source repo) — its hard-vs-soft filter interview logic and `client-profile.yaml` schema are the basis for the ICP Profile step below. `skills/icp-onboarding/references/prospeo-industries.md` is the exact 256-name Prospeo industry taxonomy — use it whenever an `industries_in`/`industries_out` filter needs to match Prospeo's enum exactly (free-text industry names like "Manufacturing" will not match; "General Manufacturing" will).

## Process

1. **Ingest inputs.** Read `tam_mapping_input` and `onboarding_form`. If neither is available, ask the user for at least one — ideally both. If only the TAM output is available (no onboarding form), proceed but flag reduced confidence in the final report, since the onboarding form is meant to anchor this work.

2. **Resolve conflicts in favor of the onboarding form.** Before building personas, reconcile: does the onboarding form name specific personas, segments, or priorities that differ from the TAM ranking? If so, the onboarding form wins — note the override and why (e.g., "TAM ranked Healthcare #2, but onboarding form states current pipeline is 80% Healthcare — treating as top priority").

3. **Select top-priority segments.** Take `top_segments_count` segments, using the TAM ranking as the base and the onboarding form as the override signal from step 2.

4. **Identify personas per segment.** For each selected segment, identify the 3 most qualified decision-maker personas. Start from anything the onboarding form states directly about who buys; where it's silent, use `exa_search.py` to validate typical buyer titles for that segment + solution category (C-suite/VP/Director/Manager levels). Personas can recur across segments (e.g. "VP of Operations" showing up in two industries) — that's expected and useful for building Pain-Qualified Segments later; don't treat it as duplication to avoid.

5. **Profile each persona.** For every persona-segment combination (minimum 9 total — 3 personas × 3 segments), build:
   - **Demographic Profile:** job titles and variations across seniority levels, department/functional area, reporting structure and influence level, typical experience/background
   - **Psychographic Profile:** primary responsibilities and KPIs, daily workflows and operational challenges, technology adoption behavior, communication style and information consumption habits
   - **Pain Point Analysis**, each quantified with business impact where data supports it (cite or clearly estimate — never invent a number):
     - Operational pains — day-to-day frustrations/inefficiencies
     - Strategic pains — growth obstacles, competitive pressure
     - Personal pains — career impact, performance concerns
     - Financial pains — budget constraints, ROI pressure
   - **Buying Behavior:** research process and info sources, evaluation criteria, typical budget authority and approval process, timing patterns for evaluation, preferred vendor engagement style

6. **Build Pain-Qualified Segments (PQS).** Group personas across segments by shared pain points — this is what makes campaign targeting efficient. For each PQS:
   - Segment name (descriptive)
   - Common pain point
   - Pain triggers (events that amplify the pain)
   - Impact quantification (business cost of leaving it unresolved)
   - Solution urgency (timeline pressure)
   - Message angle (how to position the value prop for this pain)

7. **Prioritization matrix.** Rank every persona-segment combination on: pain severity/business impact, solution fit and competitive advantage, accessibility/contactability, budget authority and decision speed, and volume of qualified prospects available. Show reasoning, not bare scores.

8. **Checkpoint.** Save raw working notes to `Clients/{client_company}/.tmp/{client_company}_icp_raw.md` as you go — create `Clients/{client_company}/` first if it doesn't exist.

9. **Deliverable.** Produce persona profiles + PQS + prioritization reasoning via `/docx`, saved to `Clients/{client_company}/deliverables/{client_company}_ICP_Profiles.docx`. If the user wants the prioritization matrix as a sortable table, also produce a companion `/xlsx` in the same folder.

10. **Client ICP Selection Gate — do not skip, do not auto-select.** First ask directly: *"Do you want to start with a single ICP, or work multiple ICPs in parallel?"* Then present the Pain-Qualified Segments + their highest-priority persona as a short numbered list (name, common pain, message angle, one-line why it's a fit — same shape used by `gtm-kickoff`'s own Step 5, since this gate now lives natively here rather than only in that orchestrator). If single, ask which one. If multiple, let the client multi-select from the list — there's no fixed cap, but if the count is large, say so before continuing so they can scope down. The prioritization matrix from step 7 is a recommendation, not a decision — don't default to the top-ranked PQS without an explicit answer. Each selection gets its own ICP Profile in the next step, never a combined one.

11. **Build the ICP Profile — one per selected PQS.** For each PQS/persona-segment combination the client picked, translate it into a structured, filterable profile:
    - **Split every criterion into hard vs. soft**, using the exact litmus test from `skills/icp-onboarding/SKILL.md`: *"If you find someone who matches everything except this, do you reach out anyway — yes or no?"* No → hard filter (must match). Yes → soft preference (log it, don't filter on it). Ask the client directly for anything genuinely ambiguous rather than guessing; common defaults from the reference skill: job titles and defining industries are usually HARD; headcount/revenue bands are often SOFT at the edges; triggers (recent funding, new hire, tech installed) are ALMOST ALWAYS SOFT — they're personalization signals, not filters, and treating a trigger as a hard filter typically shrinks the list 20x for no real precision gain.
    - **Match industries to Prospeo's exact taxonomy** (`skills/icp-onboarding/references/prospeo-industries.md`) wherever the segment maps onto one of its 256 valid names — this is what makes the profile directly usable by `execution/prospeo_search.py` and (once connected) the GetLeads/Clay MCP tools without a manual re-translation step.
    - **Write the profile file** using the schema below, one file per selected PQS, saved to `Clients/{client_company}/deliverables/{client_company}_{icp_slug}_ICP_Profile.yaml` (`icp_slug` = a short kebab-case slug of the PQS name, e.g. `scaling-pipeline-vp-sales`).
    - **Print the YAML back to the client and confirm it looks right** before treating it as final — same close-the-loop step `icp-onboarding` uses for its `client-profile.yaml`.

    ```yaml
    client_company: <name>
    icp_name: <PQS name>
    selected_from:
      pqs: <Pain-Qualified Segment name>
      persona: <primary persona title>
      segment: <TAM segment name>
    selected_at: <YYYY-MM-DD>

    persona:
      primary_title: <e.g. "VP of Sales">
      title_synonyms: [<...>]  # e.g. VP Sales, Head of Sales, SVP Sales — titles miss ~60% of matches without synonyms
      message_angle: <from the PQS>

    hard_filters:  # must match — a candidate missing any of these is not a fit
      job_titles: [<title>, <synonym>, ...]
      industries_in: [<exact Prospeo industry name>, ...]
      industries_out: []
      headcount_min: <int>
      headcount_max: <int>
      countries: [<country code>, ...]
      states: []  # optional, US only
      excluded_domains: []  # competitors, existing customers, partners

    soft_preferences:  # nice-to-have — record but never filter on these
      triggers: []  # e.g. recent_fundraise, new_hire_in_role, tech_installed:<tech>
      revenue_band: <e.g. "$3-10M ARR">  # often soft at the edges even when stated as a hard band elsewhere
      personas_to_prioritize: []  # e.g. "Director-level over VP-level at <200 headcount"

    legal:
      banned_words: []  # from lead-magnet-brainstorm/campaign-copywriting if already run, else []
      regulated_industry: <bool>
    ```

    This file is the direct input to `directives/list_builder.md`'s `icp_one_liner` (derive it from `persona.primary_title` + `selected_from.segment`), `bands` (from `hard_filters.headcount_min/max`), `geography` (from `hard_filters.countries`/`states`), and `target_titles` (from `persona.title_synonyms`) — pass the file path directly rather than re-deriving these by hand.

## Validation Requirements
Before calling this done, confirm:
- [ ] Minimum 9 persona-industry combinations developed
- [ ] Pain points quantified with business impact (or explicitly flagged as an estimate/unavailable)
- [ ] Buying behavior patterns documented per persona
- [ ] Pain-Qualified Segments clearly defined
- [ ] Messaging angles aligned to specific pain points, not generic value props
- [ ] Client has explicitly selected at least one PQS to pursue (step 10) — not auto-selected
- [ ] Every selected PQS has its own ICP Profile YAML (step 11), with every criterion marked hard or soft — no criterion left unclassified

## Outputs
- `Clients/{client_company}/.tmp/{client_company}_icp_raw.md` — raw working notes (intermediate)
- `Clients/{client_company}/deliverables/{client_company}_ICP_Profiles.docx` — persona profiles, PQS, prioritization reasoning (all segments, pre-selection)
- `Clients/{client_company}/deliverables/{client_company}_ICP_Prioritization.xlsx` (optional) — sortable prioritization matrix
- `Clients/{client_company}/deliverables/{client_company}_{icp_slug}_ICP_Profile.yaml` — one per client-selected PQS (step 11), hard/soft-filtered and provider-ready; this is the new deliverable this directive didn't previously produce
- Chat summary: top PQS and the single highest-priority persona per segment, one line each, plus which PQS(s) the client selected and confirmation the ICP Profile YAML(s) were saved

## Edge Cases
- **Onboarding form vs. TAM conflict:** onboarding form wins, always — note the override so the client can see their input was honored.
- **No onboarding form provided:** proceed from TAM output alone but flag lower confidence in the deliverable; recommend the user provide one for a sharper result.
- **Fewer than 3 plausible personas in a segment:** don't pad with implausible titles to hit the count — note the gap honestly (e.g., a very small/flat organization may only have one real buyer).
- **Persona recurs across segments:** merge into one persona profile tagged with all relevant segments rather than duplicating the writeup.
- **Cost control:** most persona content should come from the onboarding form + TAM output already gathered. Use `exa_search.py` only to fill real gaps (title validation, pain corroboration) — a handful of targeted searches, not one per persona attribute.
- **Client won't commit to a single PQS at step 10:** that's fine — build an ICP Profile for each one they name, but never silently build one for a PQS they didn't explicitly select just because it's plausible.
- **Client is unsure hard vs. soft on a criterion:** default to the reference skill's common answers (job titles/defining industries → hard; headcount/revenue edges and triggers → soft) and flag the default explicitly in the YAML rather than guessing silently — the client can correct it before the profile is used downstream.
- **Segment doesn't map cleanly onto a Prospeo industry name:** pick the closest valid name from `prospeo-industries.md` and note the approximation in `hard_filters.industries_in` as a comment; don't invent an industry name that isn't in the taxonomy.
