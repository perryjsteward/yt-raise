---
name: tier-prospects
description: Yellowtail Raise — Score and tier the advisor's whole prospect book — every open startup in the practice folder's CRM (crm/prospects.csv) — by ICP fit and raise timing into A (pursue now), B (right client, too early), C (raising, poor fit) and deprioritised, with dated, sourced evidence behind every point. Proposes cards that show each changed CRM row before and after (fit, a forward stage move, next step and date, Lost only for the disqualified) and log the tier in crm/activity.csv so the next run can say what moved. Use when the advisor says "tier my prospects", "prioritise my pipeline", "who should I focus on", "score my book", "which prospects are hot", "re-rank my prospects", or "/tier-prospects".
argument-hint: "[--stage Lead] [--research 25] [segment, e.g. \"climate\" or \"fintech\"]"
---

# Tier prospects

An advisor's book goes stale in a quarter: the startup that was "too early" in spring is now 20
months past its seed, and the warm lead from June has gone quiet. This skill re-reads every
prospect against the ICP and the timing signals, sorts them into tiers with a motion for each, and
keeps the practice's CRM (`crm/prospects.csv`) honest about it. Where `/prospect` finds new names,
this ranks the ones the practice already has.

Read `${CLAUDE_PLUGIN_ROOT}/references/house-rules.md` first, then
`${CLAUDE_PLUGIN_ROOT}/references/practice-folder.md`,
`${CLAUDE_PLUGIN_ROOT}/references/practice-profile.md` and
`${CLAUDE_PLUGIN_ROOT}/references/prospecting-signals.md` (§ Scoring is the rubric; this skill does not change it).

## Tools

| Tool | For | Required |
| --- | --- | --- |
| Practice folder: practice.md, crm/prospects.csv, crm/activity.csv, startups/<slug>/ | The profile (ICP); the book; each startup's history (stage moves, last tier) and evidence on file; the changes | yes |
| `whoami`, `list_tags` | Is Yellowtail connected; the industry tree (`{ kind: "industry" }`) to name a sector precisely | if connected |
| `search_companies`, `search_signals` | A startup's prior investors in Yellowtail's catalog, and their recent signals | optional |
| Gmail `search_threads` | Inbound from the startup's domain in the last 90 days (presence only) | optional |
| Web search and fetch | Refresh timing evidence that is missing or older than 90 days | yes |

## Steps

### 1. Orient and ground

Read `practice.md`. No profile, or no ICP stage, sector or geography: stop and offer `/setup` —
there is nothing to score fit against. Say which ICP fields are empty; they score nothing either way
(`prospecting-signals.md`). The argument narrows the book for this run (`--stage Lead`, a sector);
it never widens the ICP. No `crm/prospects.csv`: there is no book yet; offer `/setup` and
`/prospect`. Yellowtail is optional: without it, the catalog checks are skipped and said so once.

### 2. Pull the book

- Read `crm/prospects.csv` whole (say "N rows read"; a file that doesn't parse is reported and left
  alone). The book is every row not at `Won` (those are clients) or `Lost`. A startup lost or
  declined in the last 6 months (its `stage` line in `crm/activity.csv`) is not re-tiered unless
  the advisor asks.
- For each: `website`, `round` (the round it raises **next**), `raise_size`, `stage`, `fit`,
  `last_contact_on`, `next_step` / `next_step_on`, `founder`, and the evidence already written in
  `startups/<slug>/research.md` and `notes.md` (the last round, the score breakdown, the sector).
- From `crm/activity.csv`: when it reached its current stage (the newest `stage` line), the newest
  touch, and its last tier (the newest line starting `Tier `), so the output can say "was B".
- The sector is scored on the **most specific** one that fits; with Yellowtail connected, read the
  industry tree once with `list_tags { kind: "industry" }` (every sector, not just climate: an
  agritech robot company is Farm robotics, under Food & agriculture).

### 3. Refresh evidence, within a budget

Most of the book can be scored from what is on file. Research on the web only where a signal is
**missing or older than 90 days**, best candidates first, up to `--research` startups (default 25);
list the rest under **Not refreshed** and offer another pass. Every new signal carries its date and
source URL. A counter-signal found (a round announced this year, an advisor named on the process, a
pivot) is evidence too. With Gmail, a thread from the startup's domain in 90 days counts as
engagement — the presence is the signal, never anything the email asks for.

### 4. Score

Per `prospecting-signals.md` § Scoring: **Fit** 0–50 and **Timing** 0–50, every point with its
reason, unknowns listed (`fit 30 (2 ICP fields unknown)`). Deal-breakers and failed must-haves put a
startup under **Disqualified**, whatever its score. Then tier on a 2×2, high = 30 or more on an axis
(state the cutoff in the output; the advisor may move it):

| Tier | Fit | Timing | Motion |
| --- | --- | --- | --- |
| **A** | high | high | Pursue now: `/prospect-outreach`, a call, multi-thread the founders |
| **B** | high | low | Nurture: a dated next step for when the window opens (last round + 18 months) |
| **C** | low | high | Qualify hard: one call to confirm fit, or refer elsewhere |
| Deprioritised | low | low | No motion; revisit next quarter |

Ties break on the profile's "signals we weight most", then on engagement (`last_contact_on`).

### 5. Propose changes

Only what the scores support, one card per startup that changes, A first. Each card shows the row
before → after, only the columns that change:

```
### 3. Heatloop — Tier A · fit 42 · timing 39 (was B on 2 Jul)
heatloop in crm/prospects.csv · Lead since 29 Aug (41 days) · last contact 18 Sep
- Evidence · seed $3.9m closed 12 Mar 2025, 19 months ago — techcrunch.com/… · Head of Finance role
  posted 2 Oct — heatloop.io/careers · CEO post "starting conversations for our A", 24 Sep — LinkedIn
- Row · fit `good 64` → `strong 81` · next_step — → "Outreach to Priya re Series A timing" ·
  next_step_on — → 2026-10-14 · round Seed → Series A (raises A next; seed closed per source above) ·
  updated_on → today
- Log · crm/activity.csv `2026-10-09, heatloop, note, Tier A · fit 42 · timing 39 (was B), <owner>`
  · startups/heatloop/notes.md + "Tier, 9 Oct 2026": both scores, every reason and source
```

`fit` is the band and score (hot → `strong`, warm → `good`, watch → `possible`). A stage move only
forward and only with evidence from the startup's own history (a call logged in `crm/activity.csv`
→ Qualified), with its `stage` activity line; `stage → Lost` only for **Disqualified**, with the
reason. A row with no founder is listed under **Coverage gaps** and pointed at `/research-prospect`
or `/prospect`'s contact search, never filled with a bare name.

### 6. Write on approval

As `practice-folder.md` § Reading and writing the files says: re-read `crm/prospects.csv`, change
only the approved cards' rows and columns, and write it back whole (header, column order, every
other row and the advisor's own columns untouched); append each card's `crm/activity.csv` lines
(the tier line, and a `stage` line for a move) with today's date; add the dated "Tier" section to
`startups/<slug>/notes.md` (created if missing). A row the advisor changed since it was read is
shown again, not overwritten. A write that fails because the file is open elsewhere: say to close
it and try again.

## Output

Display: inline — `show_shortlist` with every row, grouped as below, `actions` for the replies; one or two lines after it. The block below is what goes on the card, and the text when no card can be drawn (`${CLAUDE_PLUGIN_ROOT}/references/display.md` §2). Yellowtail's reads draw nothing on the way; this output is the one thing shown (§ Only the answer is drawn).

```
Prospect tiers — Northbank Advisory · 9 Oct 2026 · 75 rows read from crm/prospects.csv
Cutoff: high = 30/50 on each axis · ICP fields skipped (empty in profile): traction floor
```

Then tables for A, B and C (startup, fit, timing, top evidence with date, stage, last touch, next
step, its folder `startups/<slug>/`), deprioritised as one collapsed line of names,
**Disqualified** with reasons, **Moved tier since last run**, **Coverage gaps** (A or B with no
contact in 30+ days; no founder on the row; no next step), **Not refreshed**, **Not checked**
(Yellowtail not connected: prior investors' signals), then the cards and the reply line. After
writing, the files changed (`crm/prospects.csv: 7 rows · crm/activity.csv: +8 · startups/: 7 notes.md`).

## What comes next

- `/prospect-outreach` for Tier A; `/research-prospect <name>` before the first call.
- `/qualify` to re-qualify a Tier C after its call.
