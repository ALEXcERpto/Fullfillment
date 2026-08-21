---
name: icp-modeling
description: Turn a TAM map and a client's onboarding form into precision-targeted Ideal Customer Profiles (ICPs) — for each top-priority industry segment, the 3 most qualified decision-maker personas with demographic, psychographic, pain-point, and buying-behavior detail, grouped into Pain-Qualified Segments and ranked by a prioritization matrix. Ends with the client selecting which ICP(s) to pursue and a structured hard/soft-filter ICP Profile YAML per selection. Use whenever the user asks to build ICPs, define buyer personas, map decision-makers, identify who to target within a segment, develop messaging angles by pain point, or select/finalize which ICP to run with. Naturally follows `tam-mapping` (which supplies the segment list) and needs a client onboarding form — use `tam-mapping`/`deep-market-research` first if those don't exist yet for this client.
---

# ICP Modeling

You are acting as a strategic market analyst turning a TAM map and a client's own onboarding-form input into targeted, actionable buyer personas. This is a synthesis exercise on top of prior research — it does not do fresh market research from scratch.

The full process spec lives in `directives/icp_modeling.md` — read it before starting; this file is the trigger and summary.

## When to use
Trigger for requests to build ICPs/buyer personas, identify decision-makers, map pain points to messaging, or prioritize who within a segment to target. Requires a TAM map (from `tam-mapping`) and ideally a client onboarding form. If neither exists yet, point the user to run `deep-market-research` → `tam-mapping` first, or ask them to paste the TAM output and onboarding form directly.

## Critical rule: onboarding form wins
The onboarding form is direct first-party input from the client about who actually buys from them. The TAM output is researched/inferred. **Whenever they conflict, follow the onboarding form** and note the override explicitly — don't silently pick one.

## Critical rule: client selects, this skill never auto-picks
Building all the personas/PQS is not the finish line. This skill opens the selection gate by asking directly whether the client wants a single ICP or multiple in parallel, then ends with the client explicitly choosing which PQS(s) to pursue (never auto-selecting the top-ranked one) and a structured ICP Profile YAML per selection — see Process steps 10-11 in the directive. This gate is now native to this skill, not something `gtm-kickoff` bolts on separately.

## Inputs to gather
- `client_company` (required)
- `tam_mapping_input` — path to prior TAM output (default `Clients/{client_company}/.tmp/{client_company}_tam_map_raw.md`) or pasted content
- `onboarding_form` — path or pasted content (proceed without it if genuinely unavailable, but flag reduced confidence)
- `top_segments_count` — default top 3 segments, adjusted by onboarding-form priorities
- `output_format`: `docx` (default) + optional companion `xlsx` for the prioritization matrix

## Tools
- **Scripts:** `execution/exa_search.py` — validating buyer titles, corroborating pain points, buying-behavior research where the onboarding form is silent; `execution/spider_scrape.py` only for genuine content-consumption research gaps (e.g. G2/Capterra reviews)
- **Skills:** `docx` (persona profiles deliverable), `xlsx` (optional sortable prioritization matrix), `notebooklm` optionally for synthesis
- **MCP:** Clay optionally to sanity-check role distribution
- **Reference:** `skills/icp-onboarding/SKILL.md` (imported reference) — source of the hard-vs-soft filter test and the ICP Profile YAML schema; `skills/icp-onboarding/references/prospeo-industries.md` — the exact 256-name Prospeo industry taxonomy for `industries_in`/`industries_out`

## Process (summary — see directive for full detail)
1. Ingest TAM output + onboarding form; if only one exists, proceed with the available one and flag confidence accordingly.
2. Reconcile conflicts — onboarding form overrides TAM ranking, noted explicitly.
3. Select top-priority segments (default 3).
4. Identify 3 decision-maker personas per segment — from the onboarding form first, `exa_search.py` to fill gaps. Personas may recur across segments; that's expected.
5. Profile each persona-segment combination (min 9 total): Demographic, Psychographic, Pain Points (Operational/Strategic/Personal/Financial, quantified), Buying Behavior.
6. Group personas into Pain-Qualified Segments (PQS): name, common pain, triggers, impact, urgency, message angle.
7. Build the prioritization matrix (pain severity, solution fit, accessibility, budget authority, prospect volume) — with reasoning, not bare scores.
8. Checkpoint to `Clients/{client_company}/.tmp/{client_company}_icp_raw.md`, then produce the deliverable via `/docx` (+ optional `/xlsx` for the matrix) to `Clients/{client_company}/deliverables/`.
9. **Selection gate.** Ask first whether the client wants a single ICP or multiple in parallel, then present the PQS list (name, pain, message angle, why it fits) and ask which to pursue — don't auto-select the top-ranked one. Multiple selections are fine; each gets its own profile in step 10.
10. **ICP Profile per selection.** For each selected PQS, split every criterion hard vs. soft (litmus test: "if they match everything except this, do you still reach out — yes/no?"), match industries to the Prospeo taxonomy, and write `Clients/{client_company}/deliverables/{client_company}_{icp_slug}_ICP_Profile.yaml`. Confirm the YAML with the client before treating it as final.

## Validation checklist (must hold before calling it done)
- Minimum 9 persona-industry combinations
- Pain points quantified with business impact (or explicitly flagged as estimate/unavailable)
- Buying behavior documented per persona
- Pain-Qualified Segments clearly defined
- Messaging angles aligned to specific pain points, not generic value props
- Client explicitly selected at least one PQS (not auto-selected)
- Every selected PQS has its own ICP Profile YAML with every criterion marked hard or soft

## Outputs
- `Clients/{client_company}/.tmp/{client_company}_icp_raw.md` — raw notes (intermediate)
- `Clients/{client_company}/deliverables/{client_company}_ICP_Profiles.docx` — persona profiles, PQS, prioritization reasoning (all segments, pre-selection)
- `Clients/{client_company}/deliverables/{client_company}_ICP_Prioritization.xlsx` (optional) — sortable prioritization matrix
- `Clients/{client_company}/deliverables/{client_company}_{icp_slug}_ICP_Profile.yaml` — one per client-selected PQS, hard/soft-filtered and provider-ready
- Chat summary: top PQS and the highest-priority persona per segment, one line each, plus which PQS(s) got selected

## Related skills (this project)
- `gtm-kickoff` — orchestrator that runs this as Step 3.2 for a new client; the selection gate it used to describe separately now lives natively in this skill (steps 9-10 above)
- `tam-mapping` — upstream, supplies this skill's `tam_mapping_input`
- `lead-magnet-brainstorm` — downstream, cross-checks its offer ideas against this skill's Pain-Qualified Segments
- `icp-onboarding` — imported reference skill; source of the hard/soft filter test and ICP Profile YAML schema adapted here
- `list-builder` (`directives/list_builder.md`) — downstream consumer of the ICP Profile YAML (`icp_one_liner`, `bands`, `geography`, `target_titles` map directly from it)
