# Skills Registry

Reference this file before writing a new script. Use existing tools first — only create new scripts if nothing here covers the need.

---

## Layer 3a — Python Scripts (`execution/`)

| Script | Purpose | Key Args | Paid API? |
|--------|---------|----------|-----------|
| `csv_tools.py` | Dedupe, merge, filter, split CSVs | `--input`, `--output`, `--action` | No |
| `exa_search.py` | Web search via Exa AI | `--query`, `--count`, `--output` | Yes (~$0.01/search) |
| `spider_scrape.py` | Site mapping + page scraping via spider.cloud (replaces Firecrawl MCP) | `--mode map\|scrape`, `--url`, `--output` | Yes (~$0.0001/page) |
| `prospeo_search.py` | Company + person search via Prospeo (`/search-company`, `/search-person`) — tertiary source in the list-builder waterfall | `--mode company\|person`, `--filters`, `--all-pages`, `--output` | Yes (1 credit/search) |

> Add new scripts to this table when created.

---

## Layer 3b — Claude Code Skills (invoke via `/skill-name`)

### Document Generation
| Skill | What it does |
|-------|-------------|
| `pdf` | Generate PDFs from markdown or structured content |
| `docx` | Generate Word documents |
| `pptx` | Generate PowerPoint presentations |
| `xlsx` | Generate Excel spreadsheets |

### Design
| Skill | What it does |
|-------|-------------|
| `canvas-design` | Create visual designs on a canvas |
| `frontend-design` | Build frontend UI components |
| `theme-factory` | Generate design themes/color palettes |
| `algorithmic-art` | Generate algorithmic artwork |
| `web-artifacts-builder` | Build web artifacts (HTML/CSS/JS) |

### Content
| Skill | What it does |
|-------|-------------|
| `doc-coauthoring` | Collaborative document editing |
| `notebooklm` | Research synthesis and note generation |
| `file-search` | Search across files for content |

### Automation
| Skill | What it does |
|-------|-------------|
| `schedule` | Schedule recurring tasks |
| `loop` | Run iterative loops over data |
| `claude-api` | Call Claude API from within workflows |
| `skill-creator` | Create new custom skills |

### GTM & Outbound (project-specific)
| Skill | What it does |
|-------|-------------|
| `gtm-kickoff` | **Start here for a new client.** Ensures `Clients/{client_company}/` exists, then orchestrates intake → `deep-market-research` → `tam-mapping` → `icp-modeling` → `lead-magnet-brainstorm` → (client picks ICP) → `campaign-strategy` → `campaign-copywriting` → `directives/list_builder.md`, with every artifact landing under that one client folder. No research of its own — pure sequencing + gate points. |
| `deep-market-research` | Exhaustive B2B market intelligence on a client: company analysis, TAM/market landscape, value prop, competitive intel, GTM challenges. Pairs with `directives/deep_market_research.md` |
| `tam-mapping` | Segments a client's TAM into 15+ ranked, NAICS-coded industry verticals with scoring + opportunity sizing. Consumes `deep-market-research` output. Pairs with `directives/tam_mapping.md` |
| `icp-modeling` | Builds ranked buyer personas (9+ persona-segment combos) with pain-point analysis and Pain-Qualified Segments from a TAM map + client onboarding form. Ends with a client selection gate + a structured hard/soft-filter ICP Profile YAML per selected PQS. Pairs with `directives/icp_modeling.md` |
| `icp-onboarding` | Imported reference skill (Node/TS, not directly runnable in this repo) — source of the hard-vs-soft filter interview logic and `client-profile.yaml` schema adapted into `icp-modeling`'s ICP Profile output. Includes the 256-name Prospeo industry taxonomy (`references/prospeo-industries.md`) |
| `campaign-strategy` | Generates 15-25+ ranked cold outbound campaign ideas (targeting, AI personalization angle, value prop) from website research + `icp-modeling` output. Pairs with `campaign-copywriting` |
| `list-builder` | Sources the largest possible qualified company list (by domain) matching an ICP — Clay → GetLeads → Prospeo discovery waterfall + snowball loop, Claude-judged against the ICP one-liner. Fills the gap between `icp-modeling`/`campaign-strategy` and `directives/enrich_leads.md`. Pairs with `directives/list_builder.md` |
| `lead-magnet-brainstorm` | Interactive deep-dive to find a concrete free offer/hook for cold email CTAs — 4-question intake, 10-archetype library, scoring rubric, 5-10 ranked ideas. Deepens `campaign-strategy`'s Front-End Offer section |
| `campaign-copywriting` | Writes cold email campaign copy (4-step confirmation flow: direction → subject/first-line → body structure → final copy + variants.yaml). Consumes `campaign-strategy` output; hands off to `directives/outbound_campaign.md` |
| `spam-word-checker` | Always-on deliverability/spam guardrails (banned words, phishing-style language, unsubscribe-line rules) — auto-applies to every `campaign-copywriting` draft |
| `manyreach-spintax` | Converts `campaign-copywriting` variants into ManyReach `{|option1|option2|}` spintax templates. Note: ManyReach isn't yet in `outbound_campaign.md`'s MCP tool list (Instantly/SmartLead/HeyReach only) |
| `build-tam` | Build Total Addressable Market list from Apollo/Crustdata/PDL |
| `deepline-gtm` | Prospect, enrich, qualify, activate outbound via Deepline |
| `linkedin-url-lookup` | Resolve LinkedIn URLs from name + company |
| `portfolio-prospecting` | Find companies backed by a specific investor |
| `content-carousel` | Write Instagram carousel for AI/tech topic |
| `content-post` | Write Instagram single post caption |
| `content-reel` | Write Instagram Reel script |

---

## Layer 3c — MCP Tools (External Service Integrations)

### Available MCP Integrations

| Service | Capabilities | Cost |
|---------|-------------|------|
| **Gmail** | Search, read, draft/send emails | Free (Google quota) |
| **Google Calendar** | Create/list/update events, find free time | Free (Google quota) |
| **Notion** | Search, create pages/databases, update blocks | Free (Notion quota) |
| **Clay** | Find/enrich companies & contacts, run subroutines. Primary source in the list-builder waterfall | Credits (check before bulk) |
| **GetLeads** | B2B lead database — secondary company/contact discovery in the list-builder waterfall | Credits (confirm before bulk) |
| **Gamma** | Generate presentations, docs, webpages | Credits (confirm before generating) |

> Firecrawl has been replaced by `execution/spider_scrape.py` (spider.cloud) — see Layer 3a. No Firecrawl MCP integration remains in this repo's directives.

### Cost Rules for MCPs
- **Clay**: Run `get-credits-available` before any bulk enrichment (>10 rows)
- **GetLeads**: Confirm credit cost/limits once connected — not yet verified in this repo
- **Gamma**: Always confirm with user before generating — consumes credits
- **Gmail/Calendar/Notion**: Free but rate-limited; don't batch-send without confirmation

---

## Decision Guide

```
Need to process data / call an API repeatedly?
  → Check execution/ for existing script
  → If none, create execution/*.py

Need to generate a document / design?
  → Use a Claude Code skill (/pdf, /xlsx, /pptx, etc.)

Need to interact with Gmail / Notion / Calendar / Clay / GetLeads?
  → Use MCP tool directly (no script needed)

Need web search or site scraping?
  → execution/exa_search.py (search) or execution/spider_scrape.py (map/scrape)

Need company or person search (list-building)?
  → Clay MCP (primary) → GetLeads MCP (secondary) → execution/prospeo_search.py (tertiary)
```
