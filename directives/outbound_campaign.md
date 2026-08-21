# Directive: Run Outbound Campaign

## Goal
Take an enriched lead list and launch a cold email or LinkedIn outreach campaign with personalized messaging.

## Inputs
- `client_company` — name of the client this campaign belongs to (default `leads_csv` and log paths are scoped under `Clients/{client_company}/`)
- `leads_csv` — enriched CSV with `first_name`, `last_name`, `email`, `company_name`, `title` (default: `Clients/{client_company}/.tmp/{client_company}_enriched_leads.csv`, if `enrich_leads.md` was run first)
- `campaign_name` — identifier for tracking
- `sequence_config` — path to campaign JSON (default: `Clients/{client_company}/campaigns/{campaign_name}.json`, project-root `campaigns/{campaign_name}.json` still supported for non-client-scoped/ad hoc campaigns). Note: `campaign-copywriting` currently emits `Clients/{client_company}/campaigns/variants.yaml`, not this JSON schema — resolve the format gap before assuming a seamless handoff (hand-convert, or update this directive to accept YAML).
- `channel` — `email` | `linkedin` | `both`
- `dry_run` — `true` | `false` (default: true — always dry run first)

## Tools
- **Scripts:** `execution/csv_tools.py` (filter/dedupe before upload)
- **Skills:** none
- **MCP:** Instantly (email sequences), SmartLead (email), HeyReach (LinkedIn)

## Process
1. Load `leads_csv`. Run `execution/csv_tools.py --action dedupe --key email` to clean list.
2. Load sequence config from `sequence_config` (default `Clients/{client_company}/campaigns/{campaign_name}.json`).
3. If `dry_run=true`: print first 3 rows with rendered message templates. Confirm with user.
4. After user confirms: upload leads to Instantly/SmartLead via MCP.
5. Map sequence steps from config to campaign steps in tool.
6. Activate campaign — do NOT activate without explicit user confirmation in chat.
7. Save campaign ID and lead count to `Clients/{client_company}/.tmp/{client_company}_campaign_{campaign_name}_log.json`.
8. Report: leads uploaded, campaign ID, first send scheduled.

## Outputs
- Active campaign in Instantly/SmartLead with leads enrolled
- `Clients/{client_company}/.tmp/{client_company}_campaign_{campaign_name}_log.json` — audit log
- Summary in chat: leads enrolled, sequence steps, first scheduled send

## Edge Cases
- **Missing email column**: Abort and tell user to run `enrich_leads` directive first.
- **Unsubscribes**: Check against suppression list before uploading. Never re-email opted-out contacts.
- **Low deliverability domains**: Warn user if sending domain is <6 months old or not warmed up.
- **Duplicate contacts**: Dedupe on email before upload — Instantly may create duplicates otherwise.
- **LinkedIn limits**: HeyReach has daily connection limits (~20-30/day). Don't exceed.
- **Never send without dry run confirmation**: This is non-negotiable. One wrong send = reputation damage.
