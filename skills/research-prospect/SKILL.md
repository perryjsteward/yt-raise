---
name: research-prospect
description: Yellowtail Raise — Write a brief on one startup the advisor might take on as a client — founders, prior rounds and who invested, traction, the likely next round and its size, why now, and an ICP fit score with evidence — from the practice's own CRM and files first, Yellowtail's investor catalog and signals when connected, then the web. Read-only until the end, where it offers to save the brief in the startup's folder (research.md) or as a Google Doc, even before the startup is in the CRM, and to add or correct its CRM row. Use before a first call or outreach, or when the advisor says "research Heatloop", "tell me about this startup", "is [company] a fit", "brief me on [url]", "/research-prospect".
argument-hint: "<startup name or website URL>"
---

# Research a prospect

One startup, one page: enough for the advisor to decide whether to pursue it and what to say first.
It reads; the only writes are the optional ones at the end, each on a card, and all of them in the
practice folder (`practice-folder.md`), never in Yellowtail.

Read `${CLAUDE_PLUGIN_ROOT}/references/house-rules.md` first, then
`${CLAUDE_PLUGIN_ROOT}/references/practice-folder.md`,
`${CLAUDE_PLUGIN_ROOT}/references/practice-profile.md` and
`${CLAUDE_PLUGIN_ROOT}/references/prospecting-signals.md` (signals and scoring).

## Tools

| Tool | For | Required |
| --- | --- | --- |
| Practice folder: practice.md, crm/prospects.csv, crm/activity.csv, startups/<slug>/ | The profile (ICP); the startup's row, its history and earlier files; where the brief is saved | yes |
| `whoami` | Is Yellowtail connected | if connected |
| `search_companies` (`kind: "investor"`), `get_company`, `search_signals` | Its prior investors in Yellowtail's catalog, and what they've said lately | optional |
| `list_tags` | The industry tree (`{ kind: "industry" }`) to name the sector precisely | optional |
| Web search and fetch | Site, press, founders' profiles and contact search, filings | yes |
| Enrichment (Hunter, Apollo, Clay) | Founders' work email find + verify, phones | if connected |
| Gmail (search) | Past threads with the founders | optional |
| Google Drive `create_file` | Save the brief as a Google Doc (on approval) | optional |

## Steps

1. **Orient.** Read `practice.md`. No profile: write the brief anyway, skip the fit score, and say
   `/setup` would add it. No practice folder: the brief is shown, and saving it is offered only as
   a Google Doc. Yellowtail is optional: without it, the investor and signal checks in step 4 are
   skipped and listed under **Not checked**.
2. **Identify the startup.** From a URL, use its domain; from a name, search the web and confirm the
   website before anything else. Two plausible companies → ask which.
3. **The practice's own record first.** Look it up in `crm/prospects.csv` by `website` domain and by
   name (near enough; say which matched). If there is a row: its `stage`, `fit`, `round`,
   `raise_size`, founder, `next_step` and `client_project`; its lines in `crm/activity.csv`; and
   what is already in `startups/<slug>/` (an earlier `research.md`, `notes.md`). With Gmail, search
   for threads with the founders' addresses.
4. **Research** on the web, each fact with its source and date:
   - **What they do**, customers, business model, HQ, headcount (LinkedIn company page).
   - **Sector**: the most specific one that fits, from `list_tags { kind: "industry" }` when
     Yellowtail is connected (every sector, not just climate): an agritech robot company is Farm
     robotics, under Food & agriculture. None fits → the sector as the source names it.
   - **Founders**: name, title, prior companies and exits, first-time founder or not, and the
     **contact search** for each (house rules §5): LinkedIn (always: `"<name>" "<startup>"
     site:linkedin.com/in`, the about page's links), work email (the startup's site or their own
     published address → an enrichment connector if connected → a pattern only from a published
     address at the startup's domain, `unverified` with that address named), X, work phone,
     location. Each found or `not found — searched: <where>`.
   - **Rounds**: date, size, stage, instrument where public, lead and other investors, advisor named
     if any. Compare with the CRM row and an earlier `research.md`; a newer round or a different
     figure is a correction to offer (below). With Yellowtail, check each investor with
     `search_companies({ q, kind: "investor" })`; a match lets you add its recent signals
     (`search_signals` with `companyId`, last 90 days).
   - **Traction**: only what the company or press states (ARR, customers, growth). Never estimate.
   - **Signals** from `prospecting-signals.md`, and counter-signals.
5. **Likely next round.** Stage and a size range, with the reasoning shown: last round size and date,
   the stage's typical step-up *as the evidence supports it*, and any public statement. If evidence
   is thin, say "unclear" rather than a number.
6. **Score** against the ICP per `prospecting-signals.md`, showing each field and unknowns.

## Output

Display: document — a private, Yellowtail-branded artifact; cards inline (`${CLAUDE_PLUGIN_ROOT}/references/display.md` §5). Yellowtail's reads draw nothing on the way; this output is the one thing shown (§ Only the answer is drawn).

```
## Heatloop — prospect brief
heatloop.io · London · ~35 people · in your CRM: Lead, owner you (crm/prospects.csv)

**Fit 81 (hot)** · ICP 42/50 · timing 39/50 · unknown: traction

**What they do** — <2 sentences>
**Founders**
- Priya Shah, CEO (ex-Octopus Energy, first-time founder)
  LinkedIn linkedin.com/in/priya-shah (unverified; heatloop.io/about) · Email priya@heatloop.io
  (unverified; pattern from tom@heatloop.io, heatloop.io/team) · X @priyashah (her LinkedIn) ·
  Phone not found — searched: heatloop.io/contact, Hunter · Location London, GB (LinkedIn)
- Tom Reid, CTO (…) · the same five lines
**Rounds** — Pre-seed $750k, Jan 2023, led by <firm> · Seed $3.9m, 12 Mar 2025, led by <firm>; no advisor named · total raised $4.65m
**Traction** — "2,000 installers on the platform" (company blog, Aug 2026)
**Likely next round** — Series A, £8–12m, H1 2027: seed 19 months ago, finance hire, CEO post
**Why now** — <the two or three dated signals>
**Risks / counter-signals** — <or "none found">
**Angle for us** — <what the advisor's services (from the profile) would do for this raise>
**Conversations so far** — <crm/activity.csv lines / email threads, or "none">

Sources — 1. techcrunch.com/… (12 Mar 2025) · 2. heatloop.io/careers (2 Oct 2026) · …
Not found — revenue, burn, cap table
Not checked — <e.g. prior investors' signals: Yellowtail not connected>
```

"Angle for us" uses only services the profile lists. Every claim maps to a numbered source.

## Optional writes (cards, then approval)

**Always offer to save the brief**, in the CRM or not, as the first card, with the choices that apply:

```
### 1. Save the brief — Heatloop
- a · startups/heatloop/research.md in the practice folder (replaces the brief of 12 Aug; the old one's date noted at the top)
- b · a Google Doc "Heatloop — prospect brief — Oct 2026" in the profile's Drive folder   ← Drive connected
- Log · crm/activity.csv `2026-10-09, heatloop, note, Prospect brief saved (fit 81), <owner>`   ← when it has a row
Reply `1a`, `1b`, `1a 1b` or `reject 1`.
```

- **a** → write `startups/<slug>/research.md`, its first line `# Prospect brief: <startup> (<domain>)`
  and the second `Updated: YYYY-MM-DD`, so `/discovery-prep` and a later run find it. An earlier
  brief for the same startup is replaced whole by the new one, and the card says so.
- **b** → `create_file` as `${CLAUDE_PLUGIN_ROOT}/references/drive-documents.md` §3 says (the
  profile's **Documents in Drive** folder; none → ask), read back.

Then:
- **CRM row out of date or empty** → a card with the row before → after, only the columns the
  research changes or fills: `round`, `raise_size`, `fit` (`strong 81`: hot → strong, warm →
  good, watch → possible), the primary founder's `founder_email`, `founder_email_status`,
  `founder_linkedin` where the row has none or the research corrects it, `updated_on`. The other
  founders' contact lines go in `startups/<slug>/notes.md`. Written as `practice-folder.md` §
  Reading and writing the files says; a correction to a value the advisor typed is shown as such,
  never made silently.
- **Not in the CRM** → offer to add it: hand over to `/prospect` with this startup as the only
  candidate, so its row and notes go through the duplicate check and its card.

After writing, report each card in a line, then the files changed
(`startups/heatloop/research.md · crm/prospects.csv: 1 row · crm/activity.csv: +1`), or "nothing
saved" when every card was rejected.

## What comes next

- `/prospect-outreach` to the founder.
- `/qualify` if they came to you.
- `/discovery-prep` before the first call: this brief plus the discovery guide.
