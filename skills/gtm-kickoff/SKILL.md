---
name: gtm-kickoff
description: The single "start here" orchestrator for a brand-new client engagement in this project. Ensures a Clients/{client_company}/ folder exists (creating it if needed) so every artifact for this engagement lands in one place, asks intake questions, then runs deep-market-research → tam-mapping → icp-modeling → lead-magnet-brainstorm in sequence, stops to let the client pick which ICP to pursue, then runs campaign-strategy (scoped to that ICP) → campaign-copywriting → directives/list_builder.md. Use this as the very first invocation for a new client, or whenever the user says "start GTM for X", "kick off a new client", "run the full pipeline for X", or asks where to start.
---

# GTM Kickoff

The single entry point for a brand-new client. Replaces "which of the 10 GTM skills do I run first, in what order, with what inputs, and where do the files go."

This skill doesn't do research or writing itself — it's pure sequencing plus one piece of file-system bookkeeping: everything this pipeline produces for a client lives under `Clients/{client_company}/`, not scattered across the project root. Each step below hands off to an existing skill/directive, waits for its output, and threads that output into the next step's input. Read each linked skill/directive before invoking it; this file only specifies the order, the gate points, the folder, and how outputs chain together.

## When to use
- User says "start GTM for <client>", "kick off <client>", "run the full pipeline", or asks where to start
- Don't use mid-pipeline — if `Clients/{client_company}/.tmp/{client_company}_market_research_raw.md` etc. already exist, jump straight to the relevant individual skill instead of restarting from Step 1

## The client folder

Every skill and directive in this pipeline (`deep-market-research`, `tam-mapping`, `icp-modeling`, `lead-magnet-brainstorm`, `campaign-strategy`, `campaign-copywriting`, `directives/list_builder.md`, `directives/enrich_leads.md`, `directives/outbound_campaign.md`) now scopes its output paths to:

```
Clients/{client_company}/
  .tmp/           ← intermediate checkpoints (the *_raw.md, judged/candidate CSVs, enrichment JSON)
  deliverables/   ← final docx/xlsx/pdf (market research, TAM map, ICP profiles)
  campaigns/      ← variants.yaml, sequence configs for this client's campaigns
```

This isn't specific to this skill — it's the project-wide convention now for any client-scoped work in this pipeline, whether run through `gtm-kickoff` or invoked standalone.

## What this produces
By the end of a full run, all under `Clients/{client_company}/`. Note that Steps 6-9 now run once per client-selected ICP (and, within that, once per client-selected campaign idea and angle) — see "Fan-out from Step 5" below. The list here shows the shape for one ICP; multiply by however many the client picked:
- `deliverables/{client_company}_Market_Research.docx` — from `deep-market-research`
- `deliverables/{client_company}_TAM_Map.xlsx` — from `tam-mapping`
- `deliverables/{client_company}_ICP_Profiles.docx` (+ optional `.xlsx`) — from `icp-modeling`, all segments
- `deliverables/{client_company}_{icp_slug}_ICP_Profile.yaml` — one per client-selected ICP
- `.tmp/{client_company}_lead_magnets_raw.md` — from `lead-magnet-brainstorm`
- `.tmp/{client_company}_{icp_slug}_campaign_strategy_raw.md` — one per client-selected ICP, from `campaign-strategy`
- Final email copy + `campaigns/{icp_slug}_{campaign_slug}_angle{n}_variants.yaml` — one per (ICP × chosen campaign idea × chosen angle), from `campaign-copywriting`
- `.tmp/{client_company}_list_builder_qualified.csv` — from `directives/list_builder.md`

## Flow

### Step 1: Intake (asked FIRST, before touching any skill)

Ask the client these questions up front, one message, so nothing downstream needs to re-ask:

1. **Client company name** (required) — this becomes `{client_company}` in every file path below. Use the name as the client naturally refers to themselves (matches this project's existing convention — e.g. `TAMreach`, `Keyframe` — not a forced lowercase/underscore slug).
2. **Website / domain** (required unless the client genuinely has none)
3. **Known competitors** (optional — researched via Exa in Step 2 if not given)
4. **Industry hint** (optional — improves search precision in Step 2-3)
5. **Existing onboarding notes** — anything the client already has on who currently buys from them (path or pasted text). This becomes `icp-modeling`'s `onboarding_form` input in Step 3 — it's optional but materially improves persona accuracy and is the input that **overrides** researched TAM ranking wherever the two conflict.
6. **Legal/regulatory restrictions** on what the client can promise or give away — feeds `lead-magnet-brainstorm` in Step 4 so that step doesn't have to ask it again.
7. **Deliverable format preferences** if the client wants something other than each skill's default (`docx`/`xlsx`).

Don't proceed to Step 1a until at least #1 and #2 are answered.

### Step 1a: Ensure the client folder exists

Check for `Clients/{client_company}/`:
- **Already exists** (this project already has folders for several clients, created ahead of a pipeline run) → reuse it. If it already contains files from a prior run, ask whether to reuse/continue or start fresh before overwriting anything.
- **Doesn't exist** → create it now, before Step 2 runs. Subfolders (`.tmp/`, `deliverables/`, `campaigns/`) don't need to be pre-created individually — each step creates the one it needs on first write.

Do this once, up front — every step from here on assumes the folder is already there.

### Step 2: Deep market research

Invoke `deep-market-research` (paired directive: `directives/deep_market_research.md`) with `client_company`, `domain`, `known_competitors`, `industry_hint` from Step 1.

Produces `Clients/{client_company}/.tmp/{client_company}_market_research_raw.md` + `Clients/{client_company}/deliverables/{client_company}_Market_Research.docx`.

### Step 3: ICP modeling

This is a two-skill chain — `icp-modeling` needs a TAM map as input, and none exists yet:

1. Invoke `tam-mapping` with `client_company` and `market_research_input` = the Step 2 output. Produces `Clients/{client_company}/.tmp/{client_company}_tam_map_raw.md` + `Clients/{client_company}/deliverables/{client_company}_TAM_Map.xlsx`.
2. Invoke `icp-modeling` with `client_company`, `tam_mapping_input` = the file from 3.1, and `onboarding_form` = Step 1's intake answer #5 if given. Produces `Clients/{client_company}/.tmp/{client_company}_icp_raw.md` + `Clients/{client_company}/deliverables/{client_company}_ICP_Profiles.docx`.

Don't skip 3.1 even if the user seems impatient — `icp-modeling` has no TAM ranking to work from otherwise and will silently under-deliver (fewer segments, weaker prioritization).

`icp-modeling` now runs its own client-selection gate and produces the ICP Profile YAML(s) natively (its Process steps 10-11) — that used to be described as a separate Step 5 here, but the gate lives in the skill itself now so it fires correctly even when `icp-modeling` is invoked standalone, outside this orchestrator. That gate now opens by asking the client directly whether they want to pursue a single ICP or multiple in parallel — don't pre-answer this in Step 1 intake; let it happen at its natural point in Step 3.2. Step 5 below just carries the result forward.

### Step 4: Lead magnet

Invoke `lead-magnet-brainstorm`. Its 4-question intake overlaps with Step 1 — skip re-asking what's already known:
- Q1 ("what do you sell") — already covered by Step 2/3 output, don't re-ask
- Q2 ("worst pain before buying") — ask fresh, cross-check against Step 3's Pain-Qualified Segments
- Q3 ("30-min $100 favor") — ask fresh
- Q4 ("legal restrictions") — already covered by Step 1 intake #6, don't re-ask

Produces `Clients/{client_company}/.tmp/{client_company}_lead_magnets_raw.md` with 5-10 scored ideas and a top 2-3 recommendation.

### Step 5: Carry forward the client's ICP selection(s)

This gate already happened inside Step 3.2 (`icp-modeling`'s own Process steps 10-11) — the client was asked directly whether they wanted a single ICP or multiple in parallel, then picked one or more Pain-Qualified Segments, and each selection has a structured `Clients/{client_company}/deliverables/{client_company}_{icp_slug}_ICP_Profile.yaml`. This step is just a checkpoint, not a re-ask: confirm the selection and ICP Profile file(s) exist before moving on. If for some reason `icp-modeling` was run in a mode that skipped the gate (shouldn't happen per its own validation checklist), stop and run it here instead of guessing which PQS to use.

Record every chosen Pain-Qualified Segment / ICP Profile — **Steps 6-9 below run once per selected ICP**, not once total. If the client picked 1 ICP, run the chain once; if they picked 3, run it 3 times, each scoped to its own ICP Profile YAML and landing in its own `_{icp_slug}_` files. Don't merge multiple ICPs into a single campaign-strategy or copywriting pass.

### Step 6-7: Campaign strategy, scoped to each chosen ICP

For each ICP Profile from Step 5:

1. Invoke `campaign-strategy` with that ICP's Profile YAML as the primary targeting input (not the full ICP output unfiltered), plus the website and case study research already gathered in Step 2. Note in the invocation that this run should generate campaign ideas targeting *this segment specifically*, not a generic sweep across all personas from Step 3.
2. Produces `Clients/{client_company}/.tmp/{client_company}_{icp_slug}_campaign_strategy_raw.md` — 15-25+ ranked ideas for that ICP.
3. `campaign-strategy` now closes by asking the client whether they want to move forward with a single campaign idea from that table or several — let that question happen inside the skill, don't pre-answer it here. Record however many idea(s) the client picks per ICP; each one becomes its own Step 8 copywriting handoff.

### Step 8: Copywriting, scoped to each (ICP, campaign idea) pair

For every campaign idea chosen in Step 6-7 (across every ICP from Step 5), invoke `campaign-copywriting` with that one campaign idea + the corresponding ICP Profile for messaging grounding.

`campaign-copywriting` now opens by asking the client whether they want a single copywriting angle for this specific ICP+campaign pairing or multiple (its own guidance: recommend at least 3 distinct angles, more if the client asks) — let that question happen inside the skill, don't pre-answer it here. Let it then run its own confirmation flow per angle (direction → subject/first-line → body structure → final copy) — don't shortcut it. It also auto-runs `spam-word-checker` against every draft.

Produces final copy + one `Clients/{client_company}/campaigns/{icp_slug}_{campaign_slug}_angle{n}_variants.yaml` per angle the client chose for that pairing.

### Step 9: List building

Invoke `directives/list_builder.md` once per selected ICP, with `client_company` and that ICP's Profile YAML from Step 5 (`{client_company}_{icp_slug}_ICP_Profile.yaml`) — its `hard_filters`/`soft_preferences` map directly onto this directive's `icp_one_liner`/`bands`/`geography`/`target_titles` inputs, so there's no need to re-derive them from prose. Ask the client for ~10 seed companies if not already surfaced in Step 2's case-study research.

This directive has its own cost gate — confirm with the client before any sweep likely to pull more than ~50 companies through Clay in one go, and note that this cost multiplies across however many ICPs are in play.

Produces `Clients/{client_company}/.tmp/{client_company}_{icp_slug}_list_builder_qualified.csv` per ICP — the company list, ready for `directives/enrich_leads.md` next (contacts + emails), which this skill does not run automatically.

## Safeguards

- **Gate at Step 5, always.** This is the one point in the pipeline where research hands control back to the client. Don't auto-select an ICP and keep running, even if only one segment looks obviously best.
- **Don't re-run an earlier step if its output already exists** in `Clients/{client_company}/.tmp/` — check first and ask whether to reuse or redo before overwriting.
- **Don't create a second folder for the same client under a different name/casing.** If `Clients/TAMreach/` already exists, a run for "tamreach" or "TAM Reach" should reuse it, not create a sibling. Check existing folder names under `Clients/` before creating a new one.
- **Don't silently skip Step 3's TAM sub-step.** `icp-modeling` degrades quietly (fewer, weaker segments) without it rather than failing loudly — the gap is easy to miss unless you enforce the order.
- **Don't auto-launch the campaign.** This skill's pipeline ends at Step 9 (a company list per ICP). Contact enrichment (`directives/enrich_leads.md`) and sending (`directives/outbound_campaign.md`) are separate, explicit next steps — always confirm before running either, and `outbound_campaign.md` never activates without explicit chat confirmation regardless.
- **Cost awareness rolls up across the whole run.** Steps 2-3 alone can spend ~25-35 Exa searches and several spider.cloud scrapes before Step 9 even starts sourcing companies (which itself adds Clay/GetLeads/Prospeo costs). If the client is cost-sensitive, say so up front rather than letting it surface as a surprise mid-pipeline.
- **Multiplicity compounds fast — surface the fan-out before running it, not after.** Steps 6-9 run once per selected ICP, and within each ICP the client can pick multiple campaign ideas, each of which can carry multiple copywriting angles. 3 ICPs × 2 campaign ideas × 3 angles is 18 full copywriting passes from one kickoff. When Step 5 hands off more than one ICP, or a Step 6-7 gate returns more than one campaign idea, say the resulting count out loud before continuing so the client can scope down if that's more than they wanted.

## Why this skill exists

Every new client engagement in this project follows the same sequence, and without a single entry point, a new session either guesses the order, re-derives the file paths, or asks the user to spell it out from scratch each time. This codifies the actual process: research → segment → persona → offer → **client decides who to target** → strategy for that specific audience → copy → list — all landing in one client folder instead of scattered across the project root.

## What to do next

After Step 9, the pipeline continues (not run by this skill), still scoped to `Clients/{client_company}/`, per ICP:
1. `directives/enrich_leads.md` — turn the qualified company CSV into contacts + verified emails
2. `directives/outbound_campaign.md` — launch the campaign (dry-run first, always; needs the `variants.yaml`-to-JSON schema gap from `campaign-copywriting` resolved first, or hand-convert). If multiple angles were written for a pairing, confirm with the client which angle(s) actually launch — writing copy for 3 angles doesn't mean all 3 go live at once.

## Related skills (this project)

- `deep-market-research` — Step 2
- `tam-mapping` — Step 3.1
- `icp-modeling` — Step 3.2
- `lead-magnet-brainstorm` — Step 4
- `campaign-strategy` — Step 6-7
- `campaign-copywriting` — Step 8 (auto-invokes `spam-word-checker`)
- `directives/list_builder.md` — Step 9
- `directives/enrich_leads.md` / `directives/outbound_campaign.md` — downstream, not run by this skill
