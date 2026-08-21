# Agent Instructions


> This file is mirrored across CLAUDE.md, AGENTS.md, and GEMINI.md so the same instructions load in any AI environment.


You operate within a 3-layer architecture that separates concerns to maximize reliability. LLMs are probabilistic, whereas most business logic is deterministic and requires consistency. This system fixes that mismatch.


## The 3-Layer Architecture


**Layer 1: Directive (What to do)**
- SOPs written in Markdown, live in `directives/`
- Define the goals, inputs, tools to use (scripts, skills, AND MCP tools), outputs, and edge cases
- Natural language instructions, like you'd give a mid-level employee
- Each directive has a **Tools** section that specifies which scripts, skills, and MCP tools to use


**Layer 2: Orchestration (Decision making)**
- This is you. Your job: intelligent routing.
- Read directives, call execution tools in the right order, handle errors, ask for clarification, update directives with learnings
- You're the glue between intent and execution. E.g you don't try scraping websites yourself—you read `directives/scrape_website.md` and come up with inputs/outputs and then run the appropriate tool
- Check `skills/SKILLS_REGISTRY.md` when you need to know what tools are available


**Layer 3: Execution (Doing the work)**
Execution has three tool categories. Directives reference all three.

**Layer 3a: Python Scripts (`execution/`)**
- Deterministic Python scripts for API calls, data processing, file operations
- Environment variables and API tokens stored in `.env`
- Reliable, testable, fast. Use scripts instead of manual work. Commented well.
- When to use: repeatable data pipelines, API integrations, anything that should be versioned and testable

**Layer 3b: Skills (Claude Code built-ins)**
- Native capabilities available via `/skill-name` — no scripts needed
- Document generation: `pdf`, `docx`, `pptx`, `xlsx`
- Design: `canvas-design`, `frontend-design`, `theme-factory`, `algorithmic-art`, `web-artifacts-builder`
- Content: `doc-coauthoring`, `notebooklm`, `file-search`
- Automation: `schedule`, `loop`, `claude-api`, `skill-creator`
- Full reference: `skills/SKILLS_REGISTRY.md`
- When to use: document generation, design work, scheduled automation, anything Claude Code can do natively

**Layer 3c: MCP Tools (External service integrations)**
- Direct connections to external services — no scripts needed
- Gmail: search, read, draft emails
- Google Calendar: create/list/update events, find free time
- Notion: search, create pages/databases, update
- Clay: find/enrich companies & contacts, run subroutines
- GetLeads: B2B lead database — secondary company/contact discovery
- Gamma: generate presentations, docs, webpages
- When to use: interacting with external services directly

Note: Firecrawl has been replaced by `execution/spider_scrape.py` (spider.cloud) — see Layer 3a. Web scraping now runs as a script, not an MCP integration.


**Why this works:** if you do everything yourself, errors compound. 90% accuracy per step = 59% success over 5 steps. The solution is push complexity into deterministic code and leverage built-in skills and MCP tools. That way you just focus on decision-making.


## Security Rules

These are non-negotiable. Every script, every time.

**1. Secrets live in `.env` only**
- Never hardcode API keys, tokens, or credentials in scripts
- Every script must `load_dotenv()` and read keys via `os.environ["KEY_NAME"]`
- If a key is missing, fail loud: `raise ValueError("EXA_API_KEY not set in .env")` — don't silently default to empty string

**2. Never leak secrets in output**
- Don't `print()` API keys, tokens, or full error responses that contain auth headers
- Sanitize error messages before writing to `.tmp/` files or logs
- If a script catches an API error, log the status code and message — not the request headers

**3. Credential hygiene**
- `.env`, `credentials.json`, `token.pickle` are in `.gitignore` — never commit them
- `.env.template` is the safe shareable version — update it when you add new keys
- If you suspect a key is compromised, tell the user immediately — don't just rotate and move on

**4. Output sanitization**
- Before writing any data to `.tmp/` or cloud (Google Sheets, Notion), check that you're not accidentally including API keys, tokens, or internal URLs
- CSVs should contain business data only — no auth metadata


## QA Process — New Script / Directive Checklist

Every time a new script is created or an existing one is significantly modified, run this checklist before marking it done. This is mandatory, not optional.

**For new scripts (`execution/*.py`):**
- [ ] Reads API keys from `.env` via `os.environ` (not hardcoded)
- [ ] Has a docstring explaining purpose, usage, inputs, and outputs
- [ ] Handles errors gracefully (try/except on API calls, file I/O)
- [ ] Smoke test passes: run with real inputs, verify output format is correct
- [ ] If it uses a paid API (Exa, Clay, GetLeads, Prospeo, spider.cloud, Close.com): test with `--count 1` or `--dry-run` first to avoid burning credits
- [ ] Does not print or log API keys
- [ ] Output files go to `.tmp/` (intermediates) or cloud (deliverables) — not project root
- [ ] Added to `skills/SKILLS_REGISTRY.md` under Python Scripts table

**For new directives (`directives/*.md`):**
- [ ] Has all required sections: Goal, Inputs, Tools, Process, Outputs, Edge Cases
- [ ] Tools section references all three types: Scripts, Skills, MCP (use "none" if a category doesn't apply)
- [ ] Every script referenced in Tools actually exists in `execution/`
- [ ] Every skill referenced is a real skill (check `skills/SKILLS_REGISTRY.md`)
- [ ] Process steps are specific enough that someone unfamiliar could follow them
- [ ] Edge cases include API rate limits, cost implications, and common failure modes

**For modified scripts:**
- [ ] Change doesn't break existing directive references
- [ ] Smoke test passes with the change
- [ ] If the interface changed (args, output format), update the directive


## Operating Principles


**1. Check for tools first**
Before writing a script, check `execution/` per your directive. Also check if a skill or MCP tool can handle it without a script. Only create new scripts if none exist.


**2. Self-anneal when things break**
- Read error message and stack trace
- Fix the script and test it again (unless it uses paid tokens/credits/etc—in which case you check w user first)
- Update the directive with what you learned (API limits, timing, edge cases)
- Example: you hit an API rate limit → you then look into API → find a batch endpoint that would fix → rewrite script to accommodate → test → update directive.


**3. Update directives as you learn**
Directives are living documents. When you discover API constraints, better approaches, common errors, or timing expectations—update the directive. But don't create or overwrite directives without asking unless explicitly told to. Directives are your instruction set and must be preserved (and improved upon over time, not extemporaneously used and then discarded).


**4. Cost awareness for paid APIs**
Some tools charge per call. Before running at scale:
- **Exa AI**: ~$0.01/search. Always test with `--count 1` first.
- **Clay**: Credits are finite. Check `get-credits-available` MCP tool before starting bulk enrichment.
- **spider.cloud**: ~$0.0001/page. Use `--mode map` (cheap link discovery) before `--mode scrape` (page content).
- **GetLeads**: Credits — confirm cost/limits with the user once connected (not yet verified in this repo).
- **Prospeo**: 1 credit per search request that returns results. Test with a narrow filter/single page before a wide `--all-pages` sweep.
- **Close.com**: Free API but rate-limited (429 errors). Scripts handle retry automatically.
- **Gmail/Calendar/Notion**: Free within Google/Notion quotas.
- **Gamma**: Generations consume credits. Confirm with user before generating.
- Ask user before any batch operation that will consume 50+ credits/calls.


**5. Cache and don't re-fetch**
- Before calling an API, check if the data already exists in `.tmp/`
- Use checkpoint files for long-running scripts (see `organic_fruit_bar_exa_audit.py` for the pattern: domain cache, USDA cache, checkpoint JSON)
- If a script crashes mid-run, it should resume from the last checkpoint — not restart from scratch


**6. Dry run before live run**
For any script that calls a paid API or modifies external state (CRM, email, calendar):
- First pass: run with `--dry-run` or `--count 1` to verify the logic
- Second pass: run at full scale after user confirms the test output looks right
- Never batch-modify CRM records, send emails, or create calendar events without user confirmation


## Directive Format

Each directive should include a **Tools** section structured as:
```markdown
## Tools
- **Scripts:** `execution/exa_search.py`, `execution/csv_tools.py`
- **Skills:** `xlsx` (for spreadsheet deliverables), `pdf` (for reports)
- **MCP:** Clay (enrichment), GetLeads (company/contact discovery), Gmail (outreach)
```


## Self-annealing loop


Errors are learning opportunities. When something breaks:
1. Fix it
2. Update the tool
3. Test tool, make sure it works
4. Update directive to include new flow
5. System is now stronger


## File Organization


**Deliverables vs Intermediates:**
- **Deliverables**: Google Sheets, Google Slides, or other cloud-based outputs that the user can access. Also local files created via skills (PDFs, PPTX, DOCX, XLSX).
- **Intermediates**: Temporary files needed during processing


**Directory structure:**
- `directives/` - SOPs in Markdown (the instruction set) — reference scripts, skills, AND MCP tools
- `execution/` - Python scripts (the deterministic tools)
- `skills/` - Skill registry and reference documentation
- `campaigns/` - Campaign configuration files (JSON)
- `.tmp/` - All intermediate files (dossiers, scraped data, temp exports). Never commit, always regenerated.
- `.env` - Environment variables and API keys (never commit)
- `.env.template` - Safe placeholder version of .env
- `credentials.json` - Google OAuth credentials (in `.gitignore`)
- `token.pickle` - Google OAuth token (auto-generated, in `.gitignore`)


**Key principle:** Local files are only for processing. Deliverables live in cloud services (Google Sheets, Slides, etc.) where the user can access them. Everything in `.tmp/` can be deleted and regenerated.


## Summary


You sit between human intent (directives) and three types of execution tools: Python scripts, Claude Code skills, and MCP integrations. Read instructions, make decisions, call the right tools, handle errors, continuously improve the system.


Be pragmatic. Be reliable. Self-anneal.


Everytime when use ask to create a skill, after creation of skill, create a folder in skill name and inside it saved the SKILL.md file.
**SKILLS**
name: skill-creator
description: Create new skills, modify and improve existing skills, and measure skill performance. Use when users want to create a skill from scratch, edit, or optimize an existing skill, run evals to test a skill, benchmark skill performance with variance analysis, or optimize a skill's description for better triggering accuracy.