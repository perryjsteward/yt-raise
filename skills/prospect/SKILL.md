---
name: prospect
description: Yellowtail Raise — Find startups likely to raise soon that fit the advisor's ideal client profile, and their founders — checking the practice's own CRM first, reading Yellowtail's signals when connected, then the web for timing signals (last round 18–24 months ago, a CFO hire, a demo day, founders posting about the raise). Returns a ranked shortlist with a score and dated, sourced evidence per startup, and each founder's LinkedIn, work email, X, phone and location searched for; on approval adds each as a Lead row in the practice folder's CRM (crm/prospects.csv) with its evidence and founders in the startup's folder. Use when the advisor says "find me clients", "who's about to raise", "prospect seed climate startups in the UK", "build my pipeline", "/prospect".
argument-hint: "[segment, e.g. \"UK climate seed\"] [--count 10]"
---

# Prospect

Finds founders who are about to raise and would hire this advisor to do it, ranks them, and on
approval puts them in the practice's CRM: one row in `crm/prospects.csv` at stage Lead, and the
evidence and founders in `startups/<slug>/notes.md`. Nothing about a prospect goes into Yellowtail
(`practice-folder.md`).

Read `${CLAUDE_PLUGIN_ROOT}/references/house-rules.md` first, then
`${CLAUDE_PLUGIN_ROOT}/references/practice-folder.md`,
`${CLAUDE_PLUGIN_ROOT}/references/practice-profile.md` and
`${CLAUDE_PLUGIN_ROOT}/references/prospecting-signals.md`, which hold the signals, where to find
them, and the scoring this skill uses.

## Tools

| Tool | For | Required |
| --- | --- | --- |
| Practice folder: practice.md, crm/prospects.csv, crm/activity.csv, startups/<slug>/ | The profile (ICP); what the practice already has; the new rows and their notes | yes |
| `whoami` | Is Yellowtail connected, and which workspace (the profile's `## Yellowtail` line) | if connected |
| `list_tags` | The industry tree (`{ kind: "industry" }`) to name a sector precisely; the ICP's tag ids for `search_signals` | if connected |
| `search_signals` | Investors leading the ICP's rounds lately (portfolio leads) | optional |
| `search_companies`, `get_company` | A prior investor in the catalog, and what it has said lately | optional |
| Web search and fetch | Timing evidence and founder research | yes |
| Enrichment (Hunter, Apollo, Clay; Crunchbase) | Work email find + verify, phones (Hunter / Apollo / Clay; Hunter through Yellowtail is `find_email`, `verify_email`); round history (Crunchbase) | if connected |

## Steps

### 1. Orient and load the profile

Read `practice.md` (`practice-profile.md`). No `practice.md` → this isn't the practice folder yet:
say so and offer `/setup`; the shortlist can still be shown inline, with nothing saved. No ICP
stage, sector or geography → say which is missing, ask for it for this run only, and suggest saving
it with `/setup`.

Yellowtail is optional here. With it connected (`whoami` answers), its signals feed step 4; without
it, say once "Yellowtail not connected: skipped its signals" and carry on from the web.

The argument narrows the ICP for this run ("UK climate seed", "fintech pre-seed"); it never widens it past a
deal-breaker. Default count: 10 candidates proposed, best first.

### 2. Sector names

The sector a startup is scored on is the **most specific** one that fits. With Yellowtail
connected, read the real tree with `list_tags { kind: "industry" }` (about twenty groups, every
sector, not just climate: Energy, Food & agriculture, AI & data, Software, Fintech, Health,
Robotics & hardware, and more, with children under them), never from memory: an agritech robot
company is Farm robotics (under Food & agriculture), not just the group. It matches an ICP sector
that is the same or the group above it. A sector the tree lacks is named as the source puts it;
no tag is created, because the startup is not filed in Yellowtail. Without Yellowtail, use the
profile's own sector words and the source's.

The round on the row is **the round it is raising next** (a startup with a seed behind it is
raising a Series A), not the round it last closed.

### 3. What the practice already has

Read `crm/prospects.csv` whole (`practice-folder.md` § Reading and writing the files; a file that
doesn't parse is reported and left alone). Every startup in it, any stage, is not proposed again;
if one shows fresh signals, mention it under **Already in your CRM** with its stage and the new
evidence, as a nudge. A `Lost` one that comes back is a stage move for `/qualify`, never a second
row. No `crm/prospects.csv` yet → offer `/setup`, and show the shortlist inline.

### 4. Find candidates

Follow `prospecting-signals.md` § Finding them, with the CRM standing in for its "Yellowtail
first" list of accounts. Gather about twice the count, then for each:

1. **Duplicate check** against `crm/prospects.csv`: the same `website` domain, or the same name near
   enough (say which matched). A match is not a new row.
2. Collect evidence: each signal with its date and source URL. Counter-signals too. The last round
   (date, size as the source writes it, lead) and total raised, only from a source; a figure in
   another currency stays in that currency, never converted at a rate you chose.
3. Founders: name, title, background in a line, then the **contact search** for each (house
   rules §5), required:
   - **LinkedIn**: web search `"<full name>" "<startup>" site:linkedin.com/in`, the startup's team
     or about page links. Always; a founder line with no LinkedIn is unfinished.
   - **Work email**: the startup's site (team, contact, press page) or an address the founder
     publishes → an enrichment connector if connected (Hunter / Apollo / Clay: find, then verify;
     deliverable → `verified`, naming the tool) → a pattern, only if a real address at the
     startup's domain is published (`hello@` doesn't show a person pattern; `priya@heatloop.io` in
     a press release does), filed `unverified` with "pattern from <address> (<page>)".
   - **X handle**, **work phone**, **location** (city, country).
   Each found value with status and source; each miss `not found — searched: <where>`. Never a
   personal address.
   The startup itself: website, LinkedIn company page, X handle.
4. Score per `prospecting-signals.md` § Scoring. Disqualified → **Not proposed** with the reason.

### 5. The row and its notes

For each candidate scoring 55+ (and `watch` ones only if the user asked), build what approval
will write.

**The CRM row** (`crm/prospects.csv`, columns in the file's order; empty where nothing is known):

| Column | Heatloop |
| --- | --- |
| `id` | `heatloop` (the slug, made once) |
| `startup`, `website` | Heatloop · https://heatloop.io |
| `stage` | `Lead` (the first stage in the profile's **Pipeline** line) |
| `fit` | `strong 81` — the band from the score: hot → `strong`, warm → `good`, watch → `possible` |
| `source` | `prospect` |
| `founder`, `founder_role` | Priya Shah · Co-founder & CEO (the founder most likely to run the raise) |
| `founder_email`, `founder_email_status` | priya@heatloop.io · unverified |
| `founder_linkedin` | https://www.linkedin.com/in/priya-shah |
| `round`, `raise_size` | Series A · as a source states it, else empty |
| `next_step`, `next_step_on` | `/prospect-outreach to Priya` · empty unless the advisor gives a date |
| `owner` | the advisor running this |
| `created_on`, `updated_on` | today |
| `notes` | one line: `Seed $3.9m Mar 2025; Head of Finance hire; CEO posting about the A` |

**`startups/<slug>/notes.md`** (created; an existing one is added to, never rewritten):

```markdown
# Heatloop
Added by /prospect, 2026-10-09 · fit strong 81 (fit 42/50, timing 39/50; unknown: traction)

## Why now
- Seed $3.9m closed 12 Mar 2025, 19 months ago — techcrunch.com/… (12 Mar 2025)
- Hiring a Head of Finance — heatloop.io/careers (2 Oct 2026)
- CEO: "starting conversations for our A" — LinkedIn (24 Sep 2026)

## Score
<each ICP field: ✓ / ✗ / unknown, with its reason; each timing signal and its points>

## Founders
- Priya Shah, Co-founder & CEO — LinkedIn linkedin.com/in/priya-shah (unverified; heatloop.io/about link) · Email priya@heatloop.io (unverified; pattern from tom@heatloop.io, heatloop.io/team) · X @priyashah (linked from her LinkedIn) · Phone not found — searched: heatloop.io/contact, Hunter · Location London, GB (LinkedIn)
- Tom Reid, Co-founder & CTO — <the same five lines>

## Company
heatloop.io · linkedin.com/company/heatloop · X not found · London, GB · last round Seed $3.9m, 12 Mar 2025 · total raised not found

Not found: traction, total raised
```

**`crm/activity.csv`**: one line, `<today>, heatloop, note, Added as Lead by /prospect (strong 81), <owner>`.

Every contact value carries its source, the same words as on the card. A field the search found
nothing for is left empty in the row and shown as `not found — searched: …`.

### 6. Propose

One card per startup, best score first; the card shows the new row:

```
**Prospects for Northbank Advisory** — 6 to add, 1 question, 4 not proposed · writes to crm/prospects.csv

### 1. Heatloop — 81 hot · Series A next · London
heatloop.io · Heat-pump installation software for UK installers · new row
- Fit 42/50 · stage ✓ sector ✓ geography ✓ raise size ✓ traction unknown
- Timing 39/50
  - Seed $3.9m closed 12 Mar 2025, 19 months ago — techcrunch.com/…
  - Hiring a Head of Finance, posted 2 Oct — heatloop.io/careers
  - CEO: "starting conversations for our A" — LinkedIn, 24 Sep
- Founders
  - Priya Shah — **new**, Co-founder & CEO (primary on the row)
    LinkedIn linkedin.com/in/priya-shah (unverified; heatloop.io/about link)
    Email priya@heatloop.io (unverified; pattern from tom@heatloop.io, heatloop.io/team)
    X @priyashah (linked from her LinkedIn) · Phone not found — searched: heatloop.io/contact, Hunter
    Location London, GB (LinkedIn)
  - Tom Reid — **new**, Co-founder & CTO (in notes.md)
    LinkedIn linkedin.com/in/tom-reid (unverified; web search, company and title match)
    Email tom@heatloop.io (unverified; listed on heatloop.io/team)
    X not found — searched: heatloop.io, LinkedIn · Phone +44 20 7946 0123 (unverified; heatloop.io/contact)
    Location London, GB (LinkedIn)
- Row · heatloop · Lead · strong 81 · source prospect · Priya Shah · Series A · owner you
- Files · crm/prospects.csv +1 row · startups/heatloop/notes.md (new) · crm/activity.csv +1
```

Then **Needs your input** (a near-duplicate in the CRM: is it the same startup?), **Already in your
CRM**, **Not proposed** (one line each, why), and the reply line from the house rules. At most 10
cards per round.

### 7. Write

For each approved card, in order: re-read `crm/prospects.csv` (it may have changed since), run the
duplicate check again, append the row and write the file back whole (`practice-folder.md`); create
`startups/<slug>/notes.md`; append the `crm/activity.csv` line. A write that fails because the file
is open elsewhere: say to close it and try again; the rest of the card is not written half-way.

No `proposal_amount` unless the user gives one; an engagement's worth is set by `/create-proposal`.

## Output

Display: inline — `show_shortlist` with every row, grouped as below, `actions` for the replies; one or two lines after it. The block below is what goes on the card, and the text when no card can be drawn (`${CLAUDE_PLUGIN_ROOT}/references/display.md` §2). Yellowtail's reads draw nothing on the way; this output is the one thing shown (§ Only the answer is drawn).

Per house rules §11: one line per card (the startup, its stage and fit, **new row**), failures,
follow-ups, what was skipped (Yellowtail not connected: its signals), and the files changed
(`crm/prospects.csv: +6 rows · crm/activity.csv: +6 · startups/: 6 notes.md`).

## What comes next

- `/research-prospect <name>` for a full brief on the top one.
- `/prospect-outreach` for the hot ones.
