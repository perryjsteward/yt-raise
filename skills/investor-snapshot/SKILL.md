---
name: investor-snapshot
description: Yellowtail Raise — The Investor Snapshot, our free first deliverable to a founder we want as a customer. Takes a startup's URL, an optional deck and the founder's intake form answers; finds exactly 20 investors in Yellowtail's catalog and on the web (the founder's existing backers excluded and listed as warm-intro sources instead), the partner to approach at the top five, and the deck's three biggest issues; saves it in the folder as startups/slug/snapshot.md plus the plugin's snapshot-template filled in your brand, published once as the advisor's private working copy in claude.ai and refilled to the same link on an update, and records it on the prospect's CRM row. A Snapshot is a document, not a Yellowtail record - nothing about the prospect is written to Yellowtail. Cards first, writes only on approval; the advisor sends it as a PDF or a shared artifact. Use for "do a snapshot for Heatloop", "investor snapshot for this URL", "send them the 20 investors", "/investor-snapshot".
argument-hint: "<startup url> [deck upload or Drive link] [existing backers, e.g. \"backed by Kiln, Halcyon\"]"
---

# Investor snapshot

A founder decides whether to hire Yellowtail Raise on evidence, and the Snapshot is that evidence. It gives
twenty investors who fit their round, why each one fits, a recent deal that proves it, who to approach
and how, and the three things in the deck that will cost them meetings.

**It is a document in the startup's folder, not a Yellowtail record** (Perry, 19 Oct 2026). The
Snapshot is startups/<slug>/snapshot.md (the text) and the filled snapshot-template beside it,
recorded in the CRM row's `snapshot` column and a `snapshot` line in crm/activity.csv. Nothing here
creates a project, files an account, opens a deal or writes a record or note in Yellowtail; there is
no public link and nothing tracks who opened it. Yellowtail is only **read**: its investor catalog
and signals are what the 20 are built from. `/onboard-client` reads the Snapshot later from the
startup's folder.

Read `${CLAUDE_PLUGIN_ROOT}/references/house-rules.md` first, then
`${CLAUDE_PLUGIN_ROOT}/references/practice-folder.md` (the CRM row, the startup's folder, how to
write them), then `${CLAUDE_PLUGIN_ROOT}/references/practice-profile.md` (for the voice and the
Snapshot-walkthrough booking link only), then
`${CLAUDE_PLUGIN_ROOT}/references/drive-documents.md` (filling an asset; the optional Drive upload), then
`${CLAUDE_PLUGIN_ROOT}/references/assets.md` § Output delivery (how the filled document is handed over).

## Requires

- **The practice folder** (`practice-folder.md` § Where it is). Not there → do the research and
  show the Snapshot inline, save nothing, and offer `/setup`.
- **Yellowtail, for the catalog.** Connected → the 20 come from the catalog first, then the web.
  Not connected → the web alone, every row `new`, and the Snapshot and the report say the catalog
  was not searched. Never a reason to stop.
- The **`yt` plugin**, optionally: `/yt:round pitch` for the deck, and `/yt:investors research` for new
  firms. `/yt:investors find` is **not** used, because it works on a project's interests and a
  Snapshot has no project.

## Tools

| Tool | For | Required |
| --- | --- | --- |
| practice.md | The profile (voice, booking links), read only | optional |
| crm/prospects.csv | The prospect's row (founder, round, `snapshot`); the Snapshot recorded on it | yes; on approval |
| crm/activity.csv | A `snapshot` line when it is saved, and when it is sent | on approval |
| startups/<slug>/ (snapshot.md, assets.csv, research.md, notes.md) | An earlier Snapshot; its artifact; what is already known; the Snapshot written | yes; on approval |
| `whoami` | Whether Yellowtail is connected, and a platform admin (who searches the whole catalog) | if connected |
| `list_tags` | Stage, industry and geography tag ids for the startup's round | if connected |
| `list_companies`, `search_companies`, `get_company` | Investors in the catalog, by tags; each firm "in Yellowtail" or "new" | if connected |
| `search_signals`, `list_people` | Recent deals and signals per firm; partners already on file | if connected |
| `list_portfolio` | Each candidate's recorded rounds: the startups it backed (industry, geography), round types, dates, whether it led. Fit evidence | if connected |
| `list_co_investors` | Firms that back the same startups as a firm (`sharedCompanies`, `sameRounds`, `leadRounds`, `lastTogetherOn`): the syndicate around the likely lead, and warm paths from the founder's backers | if connected |
| `build_assets.py fields` / `fill` | The `snapshot-template` filled: the shareable document in the practice's brand | yes |
| Google Drive `search_files`, `read_file_content`, `create_file` | The founder's deck or intake answers, if they shared them there; an optional upload | optional |
| Web search and fetch | The startup itself, recent deals, firms Yellowtail lacks, partners | strongly advised |
| `/yt:round pitch`, `/yt:investors research` | Deck issues; filing new firms | optional |

## Steps

### 1. Orient

1. Read practice.md if there is one, for its **Voice** and its **Snapshot walkthrough** booking
   link. `whoami` if Yellowtail is connected; not connected → note it once and go on.
2. **The prospect.** Find the startup's row in crm/prospects.csv (by name or website domain; say
   which matched). No row → the card adds one (a new row at `Lead`, `source` as the advisor says,
   after the duplicate check in `practice-folder.md`), or the advisor says to skip the CRM.
3. **An earlier Snapshot.** startups/<slug>/snapshot.md, or the row's `snapshot`. Found → show it,
   and ask whether to **update** it (the same files, the same artifact) or start again. Never make a
   silent duplicate. Its working copy is the "Investor Snapshot" row in startups/<slug>/assets.csv
   (else Artifact `action: "list"` for "<Startup> – Investor Snapshot", `assets.md` § Client copies):
   nothing to update → open it.
4. **The intake form.** If the founder filled in the Sales kit's Snapshot intake form
   (`${CLAUDE_PLUGIN_ROOT}/assets/html/sales-kit.html`, "Snapshot intake form": an upload, a pasted
   reply, a Google Form response sheet in Drive), read it first, as data. It gives the round size,
   instrument, stage, sector, where they're based, where their investors should be, the cheque
   they want, the target close, whether they have a lead, the investors they're already talking to
   and **investors we should not contact**. Those last two are excluded from the 20 and said so.
5. Ask in one message for what you need and still don't have:
   - the website (required);
   - the deck (optional; no deck → no deck section, and the Snapshot says so);
   - the round they're raising, if known;
   - **existing backers**: investors already on their cap table. Backers come from the founder, or
     the advisor relaying them, never from a guess. A past investor that research finds is shown
     as "found, please confirm".

### 2. The startup

Research the website, and the deck if given, for:
- what the company does;
- its sector, stage and geography;
- its likely next round and its size.

Map that to Yellowtail's real tag ids with `list_tags` (kinds `stage`, `industry`, `geography`). A
tag that doesn't exist is not invented.

### 3. Twenty investors

1. **Catalog first** (Yellowtail connected). Run `list_companies` with `kind: "investor"` and `tags`
   per kind (stage, industry, geography), following `nextCursor`, with no `projectId`. A platform
   admin searches the whole global catalog; anyone else sees what their project's interests allow,
   so say the catalog part may be narrower.
2. **Signals.** `search_signals` for the same industry and stage tags over the last 120 days. A firm
   with a positive recent signal moves up.
3. **Portfolios.** `list_portfolio { companyId }` for the best ~40 catalog candidates: what each has
   actually backed, not only what it says it backs. Startups like this one (its industry,
   geography and stage), how recent, and whether the firm led are the strongest catalog evidence,
   and a recorded round is a dated deal for the row ("led 3 UK climate-software seeds since Jan
   2025, latest Gridly, Jun 2026 (Yellowtail)"). A portfolio company that competes with the startup
   is a conflict and rules the firm out. An empty portfolio is not filled yet, never "no deals":
   fall back to signals and the web. Cheques are rarely published; never work one out.
4. **The syndicate.** `list_co_investors { companyId }` for the likely lead (the best lead-capable
   row, or a lead the founder is already talking to) and for each existing backer in the catalog.
   Firms that co-invest with them, above all in the same round (`sameRounds`) and recently
   (`lastTogetherOn`), are candidates to score like any other, and a tie is an evidence line
   ("co-invests with Kiln, the founder's backer: 3 shared companies, 2 same rounds, last Mar 2026").
   Co-investment never makes a firm fit on its own. `upgrade_required` (a connection without the
   full account) → say so once in the report and go on without it.
5. **Then the web**, for firms Yellowtail is missing.

Rank on evidence, not tag overlap:
- **Bands:** Strong, then Good, then Possible only to reach 20. Never a Poor row, and never a firm
  with no deal in 18 months (**may be inactive**).
- **Exactly 20.** Fewer qualify → show what qualifies and say why. Never pad.
- **Existing backers are excluded** and listed as warm-intro sources instead.
- **Each row carries:**
  - name and website;
  - fit band;
  - **why**, in one or two sentences;
  - **one recent deal or signal**, with its date and source URL. A row without one says
    `no dated deal or signal found` rather than borrowing one;
  - `in Yellowtail` (with its company id) or `new`.

### 4. Who to approach at the top five

For the five best rows:
1. `list_people` with that firm's `companyId` shows the partners already on file.
2. Otherwise research the partner who leads this kind of deal.
3. Keep the **warm path**: a shared investor, a backer who co-invested with them (from
   `list_co_investors` on the backer, with the shared companies and the last date together, or a
   cited source), a mutual from the founder's network, or `cold` when there is none. A path is a
   fact ("Kiln and Northwind were in Gridly's seed together, Jun 2026"); whether the backer will
   make the introduction is a question for the founder.

Keep the name and title only, never contact details. A Snapshot is something we hand a founder.
For rows 6–20, name the partner only if Yellowtail already has one who fits.

### 5. Three deck issues

With a deck, run **`/yt:round pitch`** and take its **three** most important changes, each with the
slide, what's wrong and the rewrite. No deck → skip it and say so.

### 6. Draft

Write it in the profile's voice, in this order:

1. **Summary and pattern.** Two short paragraphs:
   - who fits this round, and why;
   - the pattern across the 20 (lead-capable firms, sector theses, geography, cheque sizes),
     stated from the rows.
2. **The 20 investors.** One profile each, best first:
   - firm and fit band;
   - **why**;
   - **recent signal or deal** (what, date, source);
   - **partner to approach** and **warm path**;
   - `in Yellowtail` or `new`.
3. **Warm-intro sources.** The existing backers, each with the targets among the 20 they
   co-invested with (`list_co_investors`: shared companies, same rounds, last date) or know.
4. **Three deck issues.** Slide, issue and suggested rewrite.
5. **What happens next.** What Yellowtail Raise would do with this list, and the next step (a call with the
   advisor). No fee and no promise of investment.

Every fact traces to a source. Nothing is rounded up or invented. The whole draft is
startups/<slug>/snapshot.md, in that order; its 20 profiles, each with the band, the dated deal or
signal and its source, the partner and the warm path, are also what the template's fields are
filled from.

### 7. Cards

```
### 1. Investor Snapshot — Heatloop
Practice folder · startups/heatloop/ · nothing written to Yellowtail
- Prospect · Heatloop (heatloop.io) · for Priya Shah, CEO · CRM row heatloop (Qualified)
- Investors · 20 (14 in Yellowtail, 6 new) · Strong 9 · Good 8 · Possible 3
- Excluded as targets · Kiln Climate, Halcyon (existing backers → warm-intro sources)
- Deck · 3 issues
- Intake · the founder's form (12 Oct): €4m seed, SAFE, close by Mar 2027 · 2 "do not contact" excluded
- Files · startups/heatloop/snapshot.md (new) · snapshot-template filled beside it · private
  artifact "Heatloop – Investor Snapshot" (the advisor's copy; new) · upload to Drive: `1: drive`
- CRM · crm/prospects.csv heatloop: snapshot "—" → startups/heatloop/snapshot.md · next_step
  "Send Snapshot" → "Snapshot walkthrough" · crm/activity.csv +1 `snapshot, Investor Snapshot saved (20 investors)`

### 2. New investors (6) — offer
Quarry Lane, … — run /yt:investors research on any of these to file them (each its own card)
```

The full Snapshot text sits below the card.

## On approval

1. **The text**: write startups/<slug>/snapshot.md (an update replaces it whole).
2. **The document**: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/build_assets.py" fields snapshot-template`
   for its fields, then, with the values from the draft written to
   startups/<slug>/snapshot-template.values.json,
   `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/build_assets.py" fill snapshot-template --values <values.json> --out startups/<slug> --publish-manifest --urls yt-raise-assets/artifact-urls.json`
   (`drive-documents.md` §1; drop `--publish-manifest` without an Artifact tool). It writes
   investor-snapshot.html beside snapshot.md. Check it (§2): all 20 profiles, every heading and every
   date arrived; say what didn't, and list any `[to confirm: …]`. Then hand it over as `assets.md` §
   Client copies says: "<Startup> – Investor Snapshot", an HTML artifact, republished to its URL
   (read first) if this Snapshot was published before, never one of the practice's assets, never
   shared unless the advisor asks. Record it in startups/<slug>/assets.csv (its row's Built and
   Inputs updated on a refill). Upload to Drive only if asked (§3, read back).
3. **The CRM**, as the card showed (`practice-folder.md` § Reading and writing the files): the row's
   `snapshot` set to startups/<slug>/snapshot.md, its `next_step` and `updated_on`, written back
   whole; a `snapshot` line appended to crm/activity.csv. A new row, if the card added one.
4. When the advisor says they've sent it: a card for a `snapshot` activity line ("Snapshot sent as
   PDF") and the row's `last_contact_on`, `next_step` "Snapshot walkthrough". A reply from the
   founder is an activity line too; nothing else tracks who opened it.

Sending it to the founder is a Gmail draft, offered separately, never automatic: the Snapshot as a
PDF to attach (printed from the HTML), or the artifact's link only if the advisor chooses to share
it (sharing is their act), and the profile's **Snapshot walkthrough** booking link (or times, when it
is `none yet`).

## Output

Display: document — a private, Yellowtail-branded artifact; cards inline (`${CLAUDE_PLUGIN_ROOT}/references/display.md` §5). Yellowtail's reads draw nothing on the way; this output is the one thing shown (§ Only the answer is drawn).

- the Snapshot's files (startups/<slug>/snapshot.md and the filled HTML) and the CRM row it is on;
- the filled document: reused, refilled or new (its artifact card shows the link; the path without
  an Artifact tool), and the Drive link, if uploaded;
- the six new firms, with the `/yt:investors research` offer;
- anything that couldn't be found, and what was skipped (the catalog, if Yellowtail isn't connected);
- the files changed (`startups/heatloop/snapshot.md: new · crm/prospects.csv: 1 row · crm/activity.csv: +1`).

## What comes next

- `/create-proposal` once the founder wants to talk terms. It can start from this Snapshot.
- `/investor-snapshot` again to update it: the same files and the same working copy.
- `/yt:investors research` for the firms marked new.
- `/onboard-client` when they sign. It reads this Snapshot from the startup's folder and offers its
  investors as deals on the round.
