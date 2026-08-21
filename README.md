# Fullfillment

A GTM/outbound operations system: Claude (via Claude Code) runs a full go-to-market pipeline — market research → TAM sizing → ICP/persona modeling → offer design → campaign strategy → cold email copy → list building → enrichment → sending — for one or more clients, each isolated in its own folder under `Clients/`.

This file is a human-oriented orientation to the repo. For the actual AI operating instructions (rules Claude follows every session), see **`CLAUDE.md`** — it's mirrored to `AGENTS.md` and `GEMINI.md` so the same instructions load in any AI coding environment. This README doesn't repeat those rules; it explains how the pieces fit together and where to look for what.

## The 3-layer architecture

| Layer | What it is | Where it lives |
|---|---|---|
| **1. Directive** | The SOP — what to do, in plain English, with a fixed Goal/Inputs/Tools/Process/Outputs/Edge Cases structure | `directives/*.md` |
| **2. Orchestration** | Claude itself — reads a directive, calls the right tools in order, handles errors, asks the user when something's ambiguous | (no files — this is Claude's live behavior each session) |
| **3. Execution** | The actual work: Python scripts, Claude Code skills, and MCP tool connections | `execution/`, `skills/`, external MCP servers |

The reasoning: LLMs are probabilistic, most business logic isn't. Pushing repeatable work into deterministic scripts and documented directives means a session is reading instructions and calling tools, not improvising a process from scratch every time.

## Directory structure

```
Fullfillment/
├── CLAUDE.md / AGENTS.md / GEMINI.md   # AI instructions (identical, mirrored)
├── README.md                            # this file
├── requirements.txt                     # Python deps for execution/ scripts
├── .env                                 # secrets (gitignored, never committed)
├── .env.template                        # safe placeholder version — copy to .env
│
├── directives/                          # Layer 1 — SOPs
│   ├── deep_market_research.md          # company/market/competitive intelligence
│   ├── tam_mapping.md                   # segment + score the addressable market
│   ├── icp_modeling.md                  # buyer personas + client ICP selection + hard/soft filter profile
│   ├── list_builder.md                  # source qualified companies (Clay → GetLeads → Prospeo)
│   ├── enrich_leads.md                  # add contacts/emails to a company list
│   ├── outbound_campaign.md             # launch a sequence (dry-run first, always)
│   ├── research_company.md              # one-off account-based sales dossier
│   └── scrape_website.md                # generic structured scrape → CSV/JSON
│
├── execution/                           # Layer 3a — Python scripts
│   ├── exa_search.py                    # web search (Exa)
│   ├── spider_scrape.py                 # site map + page scrape (spider.cloud)
│   ├── prospeo_search.py                # company + person search (Prospeo)
│   └── csv_tools.py                     # dedupe/merge/split CSVs
│
├── skills/                              # Layer 3b docs — trigger + summary for each directive,
│   │                                     # plus a few self-contained (no-directive) skills and
│   │                                     # reference-only imports. NOT auto-invocable via the
│   │                                     # Skill tool (see "Two kinds of skills" below).
│   ├── SKILLS_REGISTRY.md               # full tool reference — scripts, skills, MCP, costs
│   ├── gtm-kickoff/                     # START HERE for a brand-new client — orchestrates everything below
│   ├── deep-market-research/ tam-mapping/ icp-modeling/   # paired with the directives above
│   ├── lead-magnet-brainstorm/          # deep-dive free-offer/hook design
│   ├── campaign-strategy/ campaign-copywriting/           # 15-25 campaign ideas → written copy
│   ├── spam-word-checker/               # always-on deliverability guardrails
│   ├── icp-onboarding/, list-builder/, prospeo-search-api/, ...  # imported reference docs
│   │                                     # (mostly Node/TS from an external repo — documentation
│   │                                     #  only, not runnable here; see each SKILL.md's own notes)
│   └── ...
│
└── Clients/                             # one folder per client — everything scoped here
    └── {ClientName}/
        ├── .tmp/                        # intermediates — regenerable, not deliverables
        ├── deliverables/                # docx/xlsx/pdf reports + ICP Profile YAMLs
        └── campaigns/                   # variants.yaml, sequence configs
```

## Two kinds of "skills" in this repo — don't confuse them

1. **This project's own `skills/*/SKILL.md` docs** — trigger descriptions + process summaries paired with a `directives/*.md`. They exist so a session (or a human) can quickly see what a step does, but they are **not** registered with Claude Code's Skill tool inside this repo (there's no `.claude/skills/` folder here) — the actual work happens by reading the paired directive and calling the tools it lists.
2. **Claude Code's own built-in Skills** (`/docx`, `/xlsx`, `/pptx`, `/pdf`, and others) — these are real, invocable via the Skill tool, but they live in the **global** `~/.claude/skills/` directory, not this repo. They were missing from this environment until installed from `github.com/anthropics/skills` — see the changelog below.

## The GTM pipeline, start to finish

```
gtm-kickoff (orchestrator)
  │
  ├─ Step 2: deep-market-research  → {Client}_Market_Research.docx
  ├─ Step 3: tam-mapping           → {Client}_TAM_Map.xlsx (15+ scored segments)
  │          icp-modeling          → {Client}_ICP_Profiles.docx (9+ personas, Pain-Qualified Segments)
  │            └─ CLIENT SELECTS one or more ICPs (gate — never auto-picked)
  │            └─ produces {Client}_{icp-slug}_ICP_Profile.yaml per selection
  │                (hard filters vs. soft preferences — one file per selected ICP)
  ├─ Step 4: lead-magnet-brainstorm → 5-10 scored free-offer ideas, top 2-3 picked
  ├─ Step 6-7: campaign-strategy    → 15-25+ campaign ideas, scoped to the selected ICP
  ├─ Step 8: campaign-copywriting   → email sequence + campaigns/variants.yaml
  │            (spam-word-checker auto-applies to every draft)
  └─ Step 9: list_builder.md       → {Client}_list_builder_qualified.csv
                                       (Clay → GetLeads → Prospeo discovery waterfall,
                                        Claude-judged against the ICP, snowballed until dry)

  Not run automatically — separate, explicit steps:
  → enrich_leads.md    (contacts + emails for the qualified companies)
  → outbound_campaign.md  (launch — dry-run first, always; never activates without
                            explicit chat confirmation regardless of anything asked earlier)
```

Each step's raw output is checkpointed to `Clients/{Client}/.tmp/{client}_{step}_raw.md` before the polished deliverable is produced — if a session breaks mid-pipeline, later steps read from `.tmp/` rather than re-doing prior work.

## External service map

| Service | Role | Connection type | Status as of last session |
|---|---|---|---|
| **Exa** | Web search | Script (`exa_search.py`) | Key invalid (401) — needs rotation |
| **spider.cloud** | Site mapping + page scraping | Script (`spider_scrape.py`) | Untested — needs `SPIDER_API_KEY` |
| **Prospeo** | Company + person search (tertiary in list-building) | Script (`prospeo_search.py`) | Untested — needs `PROSPEO_API_KEY` |
| **Clay** | Company/contact discovery (primary in list-building) | MCP | Not connected |
| **GetLeads** | Company/contact discovery (secondary in list-building) | MCP | Not connected |
| **Apollo** | Contacts + emails | MCP | — |
| **Close.com** | CRM | Free API, rate-limited | — |
| **Instantly / SmartLead / HeyReach** | Sending | MCP | — |
| **Notion** | Optional deliverable destination | MCP | — |
| **Gmail / Google Calendar** | Outreach / scheduling | MCP | — |
| **Gamma** | Presentation generation | MCP, credits | — |

Firecrawl is **no longer used anywhere in this repo** — fully replaced by `spider.cloud` (see changelog).

## Setup

1. `pip install -r requirements.txt`
2. `cp .env.template .env` and fill in real keys (see table above for what's currently missing)
3. Connect the MCP servers this pipeline needs (Clay, GetLeads at minimum) via `claude mcp` or your client's connector settings — this can't be done from inside a session
4. Confirm Claude Code's `docx`/`xlsx`/`pptx`/`pdf` skills are present in `~/.claude/skills/` (see changelog if not — they're a one-time global install, not part of this repo)

## Known open gaps

- `campaign-copywriting` emits `campaigns/variants.yaml`; `outbound_campaign.md` expects `campaigns/{name}.json` at the same path. Not yet reconciled — hand-convert or fix the schema mismatch before a real launch.
- `Clients/pipeline_tech/` uses a lowercase-underscored folder name, inconsistent with the natural-casing convention used everywhere else (`Keyframe`, `TAMreach`, `Tarriffreclaim`, `urvaprep`). Not renamed as of this writing.
- No bulk email-validation integration exists (`enrich_leads.md` has no verifier wired in) — provider-reported "verified" status is not the same as third-party validation; don't treat it as send-ready.
- GetLeads has no accessible REST documentation (JS-rendered docs site) — its role in `list_builder.md` is scoped as an MCP dependency, unverified beyond its own "REST endpoints & MCP tools" tagline.

## Where to look for more detail

- **`CLAUDE.md`** — the operating rules Claude actually follows (security, QA checklist, cost awareness, self-annealing loop)
- **`skills/SKILLS_REGISTRY.md`** — the full tool reference table (every script, skill, and MCP integration with cost notes)
- **`skills/gtm-kickoff/SKILL.md`** — the master pipeline sequencing doc, if you want the step-by-step detail this README summarizes
- **`MEMORY.md`** — running log of session-by-session decisions and learnings (auto-updated by Claude; useful for "why is it built this way" archaeology)
