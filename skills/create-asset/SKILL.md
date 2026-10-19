---
name: create-asset
description: Yellowtail Raise — Make a sales asset for the advisor's practice — a credentials one-pager, a case study of a past raise, or a capabilities deck tailored to one prospect — using facts only from the Yellowtail Raise profile, the practice folder's CRM and the startup's own folder, and Yellowtail's investor coverage, never invented clients, results or numbers. Structure from the plugin's own assets (the offer deck and the playbook's wording, in the practice's brand), never a template in Google Drive. Publishes it as a private claude.ai artifact where artifacts are available (local markdown or HTML otherwise), and uploads to Drive only when asked. Use when the advisor says "make me a one-pager", "write up the Juniper raise as a case study", "a capabilities deck for Heatloop", "credentials for this founder", "/create-asset".
argument-hint: "one-pager | case-study <client> | deck [for <startup>]"
---

# Create asset

Three kinds of sales material, one rule: every fact on it is one the advisor has stated, the
practice folder records, or Yellowtail's catalog holds. A credentials page with a made-up "£200m raised" ends a practice; an honest one with three
real raises wins clients.

Read `${CLAUDE_PLUGIN_ROOT}/references/house-rules.md` first, then
`${CLAUDE_PLUGIN_ROOT}/references/practice-folder.md` (the CRM, the startups' folders, the asset
registry), `${CLAUDE_PLUGIN_ROOT}/references/practice-profile.md` (track record and its shareable
markers, services, voice), and
`${CLAUDE_PLUGIN_ROOT}/references/assets.md` (the brand and the practice's customisations, and **Output
delivery**: how the finished file is handed over).

## Tools

| Tool | For | Required |
| --- | --- | --- |
| practice.md | The profile: track record, services, team, voice | yes |
| crm/prospects.csv, crm/activity.csv | A tailored deck's prospect (its row and history); `Won` rows for a case study; the `note` line on approval | for tailored / case study |
| startups/<slug>/ (research.md, notes.md, assets.csv) | The prospect's or client's facts; where its asset is recorded | for tailored / case study |
| `list_tags`, `list_companies` | Investor coverage figures (as in `/prospect-outreach` step 7) | optional; Yellowtail connected |
| assets.csv; `build_assets.py build --only offer-deck --formats html` | The practice's Offer Deck artifact (or, unpublished, a fresh build) in its brand: the starting point for a capabilities deck | for a deck |
| Google Drive `create_file`, `read_file_content` | Upload the finished file, if the advisor wants it in Drive | optional |

## The three assets

| Asset | Contents | Structure from |
| --- | --- | --- |
| **One-pager** | Who we are, who we help (the ICP in plain words), services, how we work (process in 4–5 steps), track record (shareable lines), team, contact | The contents here; the services and process as the playbook words them (`${CLAUDE_PLUGIN_ROOT}/assets/html/playbook.html`, or the practice's copy) |
| **Case study** | The client (or "a Series A climate company" if anonymised), the situation, what we did, the outcome as stated, timeline, a quote only if the advisor supplies it with permission | The contents here |
| **Capabilities deck** | 8–10 slides: the prospect's situation and round (from its CRM row and research.md), our approach for it, investor landscape (Yellowtail coverage, as true today), process and timeline, team, track record, engagement model (services; fees only if the advisor asks, copied from the profile) | The offer deck (`${CLAUDE_PLUGIN_ROOT}/assets/decks/offer/deck.json` and its slides, or the practice's copy): its order, its wording for the tracks and the Snapshot |

## Steps

1. **Orient.** Read practice.md (`practice-folder.md` § Where it is: not the practice folder → make
   the asset and hand it over, recording nothing). Note which track-record entries are shareable,
   anonymised or not to be used. Yellowtail is only for coverage figures; not connected → leave
   them out and say so.
2. **What and for whom.** From the argument. A case study needs a named entry in the profile's track
   record; if it isn't there, ask the advisor for the facts and whether it may be shared, and
   suggest adding it to the profile with `/setup`. A tailored deck needs the prospect's
   row in crm/prospects.csv and its startups/<slug>/ folder (research.md, notes.md).
3. **Gather facts** and mark each with its source: profile line, CRM row or activity line, the
   startup's research brief, Yellowtail figure
   (with today's date), or the advisor's answer in this conversation. Missing facts are asked for in
   one message, or the section is left out; never "approximately".
4. **Structure.** From the table above: the plugin's assets in the practice's brand (their own
   copies in `.yt-raise/overrides/` when `/customise-playbook` made them). Never look for a
   template in Drive.
5. **Write** in the profile's voice. Outcomes are stated as the advisor stated them ("closed a £6m
   Series A in 14 weeks"), never improved. Anonymised clients are never identifiable (no name,
   logo, founder name or unique detail). Entries marked "no" are never used.

## Card

```
### 1. Capabilities deck — for Heatloop (Series A)
- File · "Heatloop — Northbank capabilities — Oct 2026" (slide text in markdown, the offer deck's
  order, in the practice's brand) in startups/heatloop/ · private artifact "Heatloop – Northbank capabilities" · upload to Drive: `1: drive`
- Facts used (9) · 3 track-record entries (2 named, 1 anonymised) · 46 Series A climate investors
  in Yellowtail (today) · Heatloop's seed and hiring (startups/heatloop/research.md, sourced)
- Left out · fees (not asked for) · case study quote (none supplied)
- Log · startups/heatloop/assets.csv: the artifact · crm/activity.csv +1 `note, Capabilities deck made`
<outline: one line per slide>
```

## On approval

Write the file locally (markdown; for a deck, the slide text per slide, ready to paste into the
offer deck's .pptx from `/export-assets`), then hand it over as `assets.md` § Output delivery says: with an
Artifact tool, its own private artifact titled as on the card ("<Prospect> – <Practice> capabilities",
"<Practice> – Credentials", "<Client> – Case study"). Look for it first, and republish to its URL
(read first) when it exists rather than making another: Credentials is a row in the practice's
assets.csv, a case study a row in that client's startups/<slug>/assets.csv, and a tailored deck a row
in the prospect's startups/<slug>/assets.csv; else Artifact `action: "list"` by exact title. Record
it in the same place (`assets.md` § The asset registry and § Client copies). A
prospect's deck is never one of the practice's assets and never shared automatically. Without one, the path. Upload it to Drive only if asked
(`${CLAUDE_PLUGIN_ROOT}/references/drive-documents.md` §3). For a tailored deck,
append the card's `note` line to crm/activity.csv (`practice-folder.md` § Reading and writing the
files). Nothing is sent.

## Output

Display: document — a private, Yellowtail-branded artifact; cards inline (`${CLAUDE_PLUGIN_ROOT}/references/display.md` §5). Yellowtail's reads draw nothing on the way; this output is the one thing shown (§ Only the answer is drawn).

Whether it was new or republished (its artifact card shows the link; the file path without an Artifact tool), the Drive link, if uploaded, the facts list with sources, what was left out and why, and the files changed (`startups/heatloop/assets.csv: +1 · crm/activity.csv: +1`).

## What comes next

- `/prospect-outreach` with the asset linked.
- `/create-proposal` when the prospect is ready.
