---
name: manyreach-spintax
description: Converts finished cold email copy into ManyReach spintax format — {|option1|option2|option3|} variation blocks combined with {{VARIABLE}} personalization — so a single email template generates many unique-looking sends instead of exact duplicates, reducing spam-filter flagging. Use when the user asks to "add spintax", "spin this email", "convert to spintax", "make this ManyReach-ready", or when campaign-copywriting's separate full email variants (Variant A/B/C) should be merged into one spun template for ManyReach instead.
---

# ManyReach Spintax

Source: [How to Use Spintax in Cold Emails](https://www.manyreach.com/blog/how-to-use-spintax-in-cold-emails) (ManyReach blog).

## What Spintax Is

Spintax ("spinning syntax") generates multiple variations of the same message from one template. In cold email, it exists to defeat spam filters and "this looks like a mass email" detection — each send reads as slightly different wording even though it's the same campaign, without hand-writing a separate email per variation.

## Syntax

**Variation block:** `{|option1|option2|option3|}`

Example: `{|great|wonderful|productive|}` renders as one of those three words, picked per send.

**Personalization variables:** `{{VARIABLE_NAME}}` — placeholders filled from the contact list (CSV/CRM). Common ManyReach variables: `{{FIRST_NAME}}`, `{{COMPANY}}`, `{{INDUSTRY}}`, `{{JOB_POSITION}}`. (Note: other cold-email tools use different variable formats — `{first_name}`, `[[first_name]]`, `%first_name%` — ManyReach specifically uses the double-curly-brace format.)

**Variables inside spintax blocks** — the real power move, combine both:
```
{|What challenges do you face in {{job position}}?|What solutions have you discovered for overcoming obstacles in {{job position}}?|}
```
```
{|It was great to meet you at {{Location}}|I came across your profile while researching {{Industry}}|} and thought I'd reach out.
```
```
{|Would love to learn about your goals for {{Year}}|How are you planning to tackle {{specific challenge}}?|}
```

This multiplies the variation space: N spintax options × M distinct variable values = N×M effectively unique openers, not just N.

## ManyReach Platform Steps

1. Log into ManyReach → **Campaigns** → **Create Campaign**
2. Open the campaign editor → **Steps**
3. Click **Spin** for two ready-made presets, or type `{|` / `|}` manually to build your own:
   - **Opening** preset: `{|Hello|Hi|Good morning|}`
   - **Closing** preset: `{|Thanks|Cheers|Regards|Greetings|Sincerely|Best wishes|Kind regards|Best|}`
4. Click **AB Test** to try different variations and compare performance
5. Click **Personalization** in the email body editor to insert the variable list pulled from your uploaded contact data — only use variables you actually populated in the CSV

## Converting campaign-copywriting Output Into Spintax

`campaign-copywriting` in this project produces full separate email variants (Variant A/B/C) as distinct drafts. ManyReach spintax works differently: it's usually **one template** with spin blocks around the words/phrases that differ, not three full separate emails. When asked to make copy "ManyReach-ready," merge the variants rather than pasting them side by side:

1. Line up the variants sentence-by-sentence. Where they say the same thing, keep it as-is.
2. Where they diverge in wording (opener phrasing, a synonym, the CTA phrasing), wrap the differing options in `{|option1|option2|option3|}`.
3. Leave `{{variables}}` untouched — don't spin a variable itself, only the words around it.
4. Don't over-spin. A `{|...|}` block on every third word reads as robotic and hurts readability more than it helps deliverability. Spin openers, closers, and 1-2 key phrases per email — not every sentence.

**Example — merging two variants into one spintax template:**

Variant A opener: `{{first_name}}, noticed {{company_name}}'s organic traffic is down.`
Variant B opener: `{{first_name}}, saw {{company_name}}'s traffic dipped recently.`

Merged: `{{first_name}}, {|noticed|saw|}` `{{company_name}}'s` `{|organic traffic is down|traffic dipped recently|}.`

Full line: `{{first_name}}, {|noticed|saw|} {{company_name}}'s {|organic traffic is down|traffic dipped recently|}.`

## Critical: Re-run spam-word-checker on every branch, not just one

A spintax block creates multiple real sentences that will actually get sent. Running `spam-word-checker` against only the "default" reading of the template isn't enough — expand each `{|...|}` block mentally (or literally, if it helps) and check every resulting combination, since a banned word hiding in only one branch of a spin block will still ship on whatever fraction of sends pick that branch.

## Benefits (why bother)

- **Personal touch** — variables make the email read as tailored, not templated
- **Better responses** — personalized emails get opened and replied to more
- **Test what works** — spin blocks double as lightweight A/B tests
- **Saves time** — one spun template instead of writing N full emails by hand
- **Avoids spam filters** — no two sends are byte-identical, which matters for mass-send detection
- **Increases reply/conversion rates** — the combined effect of the above

## Output

There's no dedicated script or MCP tool for this in the project — the output is spun copy text, ready to paste directly into the ManyReach **Steps** editor. If working from a client's campaign, save the spun template alongside the source copy at:
```
.tmp/{client_company}_manyreach_spintax_{campaign_name}.txt
```

## Edge Cases / Integration Notes

- **ManyReach isn't currently in this project's tool roster.** `directives/outbound_campaign.md` lists Instantly, SmartLead, and HeyReach as the MCP sending tools — ManyReach isn't one of them. If the user is actually sending through ManyReach, that directive needs an explicit update to add it (don't assume it's already wired up); flag this rather than pretending the handoff from `campaign-copywriting`'s `variants.yaml` to a live ManyReach send is automated.
- **Variable naming mismatch:** `campaign-copywriting`'s Variable Schema uses lowercase `{{first_name}}`, `{{company_name}}` (this project's convention); ManyReach's own examples use `{{FIRST_NAME}}`, `{{COMPANY}}`. Confirm the actual variable names in the user's ManyReach contact list/CSV headers before pasting spun copy in — a mismatched variable name renders literally instead of substituting.
- **Nesting:** the source material doesn't document nested spintax (`{|a|{|b|c|}|}`) or a hard character/depth limit — don't assume either works; keep spin blocks flat and test one spun email in ManyReach's preview before sending at scale.

## Related skills (this project)

- `campaign-copywriting` — produces the source email variants this skill merges into a spun template
- `spam-word-checker` — must clear every possible branch of the final spintax, not just the default reading
- `directives/outbound_campaign.md` — currently launches via Instantly/SmartLead/HeyReach, not ManyReach — see integration note above
