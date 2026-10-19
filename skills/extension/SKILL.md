---
name: extension
description: Yellowtail Raise — When a Yellowtail Raise client's plan is ending (month 3 for Raise Now, month 6 for Raise Ready), prepare the extension conversation - the renewal heads-up block for the Friday report, the decision email from the Reporting kit and, if they continue, the month plan. Dates come from the round's timeline in the client's Yellowtail project (plan end and extension notice), falling back to the signed proposal, with a card to write any missing milestone. Terms come only from the profile and the client's signed proposal or letter in the practice folder; the outcome is logged in the folder's CRM. If the price or scope changes, fills the extension-addendum template with build_assets.py, clauses verbatim and checked, as the advisor's private artifact (Docs where available), refilled to the same link only when the terms change. Cards first, drafts only, writes on approval. Use when the advisor says "Heatloop's plan ends soon", "extension for Heatloop", "renewal email", "do they continue", "/extension".
argument-hint: "<client name> [--addendum]"
---

# Extension

A plan ending is a decision for the founder, and they should make it on the pipeline's evidence,
with time to give notice. This skill writes the three things that conversation needs and, only if
the terms change, the addendum.

The engagement is in **the practice folder** (`practice-folder.md`): the client's row in
`crm/prospects.csv` (`client_project` names its Yellowtail project), its log in `crm/activity.csv`,
the signed proposal or engagement letter in `startups/<slug>/`. The round and its timeline are in
**the client's project in Yellowtail**.

Read `${CLAUDE_PLUGIN_ROOT}/references/house-rules.md` first, then
`${CLAUDE_PLUGIN_ROOT}/references/practice-folder.md`, then
`${CLAUDE_PLUGIN_ROOT}/references/practice-profile.md` (the **Fees** rules: copied, never computed
into new terms), then `${CLAUDE_PLUGIN_ROOT}/references/drive-documents.md` (filling and checking an
asset) and `${CLAUDE_PLUGIN_ROOT}/references/assets.md` § Output delivery. The wording to start from is the Reporting kit
(`${CLAUDE_PLUGIN_ROOT}/assets/html/reporting-kit.html`): "Report block", "Extension decision email"
and "Month plan" (the practice's copy in `.yt-raise/overrides/html/` if they customised it).

## Tools

| Tool | For | Required |
| --- | --- | --- |
| `practice.md` (plain file) | The profile: tracks, extension terms, voice; the practice's workspace | yes |
| `crm/prospects.csv`, `crm/activity.csv` (plain files) | The client's row (stage `Won`, `client_project`, founder); the `signed` line (signing date) | yes |
| `startups/<slug>/` (plain files) | The signed `proposal.md` or `engagement-letter.md`: track, extension terms | yes |
| `whoami`, `get_project`, `list_project_members` | The client's project; its guests (recipients) | when connected |
| `list_pipelines`, `get_pipeline`, `list_deals` (client round) | The round: open, won and lost deals, every page | yes |
| `list_milestones` | The round's timeline: `kickoff`, `plan_end`, `extension_notice` | yes |
| `create_milestone`, `update_milestone` | A missing date; the next plan end once they extend | on approval |
| Yellowtail `list_history` | Momentum over the plan: `{ projectId, entityType: "deal" }` | yes |
| `build_assets.py fields` / `fill` | The `extension-addendum` filled (markdown, published as a Docs artifact or HTML) | for the addendum |
| `startups/<slug>/assets.csv` (plain file) | An earlier Extension Addendum artifact and its Inputs | for the addendum |
| Google Drive `create_file`, `search_files` | A signed copy kept only in Drive; optional upload of the month plan or addendum | optional |
| Gmail `create_draft` | The decision email | optional — paste-ready text without it |
| `crm/prospects.csv`, `crm/activity.csv` | Log and next step on the client's row | on approval |

## Steps

### 1. Dates and terms

Read `practice.md` and the client's row in `crm/prospects.csv`, then the client's project and round
(as `/client-health` step 1: the row's `client_project`). **No client project** (Yellowtail not
connected, or not onboarded yet): the dates come from the signed document, shown as "from the
proposal", the pipeline section is left for the advisor to fill (step 2 is **not visible**), and
the timeline cards are skipped. Say what was skipped and, once, how to connect: an account (request
access at https://www.yellowtail.club), the Yellowtail connector (`CONNECTORS.md`), then
`/setup yellowtail` and `/onboard-client`.

- **Dates, from the timeline**: `list_milestones { pipelineId }` on the round. **Plan end** is
  `plan_end`; **the last day to give notice** is `extension_notice`; the first extension month
  starts the day after plan end. A milestone missing → the signed proposal (or letter): the
  `kickoff` milestone (else its start date) plus the plan length in its terms, and the notice from
  its extension clause; shown as "from the proposal" with a card to write it to the timeline. A
  date that disagrees with the proposal (the plan was moved) → the timeline wins, and the history
  (`list_history { projectId, entityType: "pipeline" }`, `milestone_rescheduled`) says why.
- **Terms, from the signed proposal or letter**, never from habit: track, plan length, the
  extension (price per month, rolling, notice). `startups/<slug>/proposal.md` (signed on the date
  of the `signed` line in `crm/activity.csv`); a separate signed letter (`engagement-letter.md`,
  the signed copy beside it) if the client has one, whose terms win. The
  profile's current terms are the example: extension **15,000 DKK per month, rolling**, starting
  after month 3 (Raise Now) or month 6 (Raise Ready), with **14 days' notice before the end of the
  month**. The signed terms win where they differ; nothing signed found → show the profile's terms
  labelled "standard terms, not this client's" and draft nothing to the client until the advisor
  confirms.

### 2. The pipeline, honestly

From the round: investors reached, first calls and second meetings, live conversations (deals in
diligence or term sheet, by name), committed (hard and soft, per currency, never converted), passes
and their reasons, momentum this month against last (`list_history`). This is the evidence for the
recommendation.

### 3. Draft

1. **Renewal heads-up block** for the Friday report (`/client-update` takes it as a section), from
   the kit's "Report block": the plan ends on <plan_end>, the notice date (<extension_notice>), what
   we recommend, and that a separate email follows.
2. **Decision email** to the founders, three weeks before plan end, following the kit's "Extension
   decision email": **Where we are** (numbers from step 2), **My recommendation** (**continue** or
   **close**, with the reason in one sentence), **If you continue** (the extension price and
   notice, quoted from the signed terms; "nothing to sign" only when the terms don't change and the
   signed terms say it rolls on), **If you stop** (what `/close-out` delivers, and when), and the
   date we need an answer by (`extension_notice`). In the profile's voice, under 250 words. Never
   promises investment.
3. **Month plan** (if continuing), following the kit's "Month plan": focus, targets, the investors
   to reach (named, from the round's open deals and the next tier of the list), what changes from
   the last month and why, and key dates from the timeline (weekly checkpoints, the next notice
   date).

### 4. Terms change? The addendum

Only if the advisor says the **price or scope** changes (`--addendum`, or a reply). Fill the
`extension-addendum` asset (`drive-documents.md` §1–2); it is the plugin's template or the
practice's own lawyer-approved copy, never a Drive file:

- **published before?** `startups/<slug>/assets.csv` (no file or row → Artifact `action: "list"`
  for "<Client> – Extension Addendum"). One for this month whose Inputs (price, scope,
  dates) still match → open it; refill only when asked or the terms changed;
- `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/build_assets.py" fields extension-addendum` for its
  fields; values only in its placeholders, every clause untouched;
- on approval,
  `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/build_assets.py" fill extension-addendum --values <values.json> --out yt-raise-assets/clients/<client-slug> --formats md --publish-manifest --urls yt-raise-assets/artifact-urls.json`
  (`docx` added to `--formats` only when the advisor wants the Word file);
- once it passes the verbatim check, handed over as `assets.md` § Client copies says: "<Client> –
  Extension Addendum" (`DRAFT` and the month in the document), from the Docs type where listed,
  republished to its URL when it exists, and its row in `startups/<slug>/assets.csv` with its Inputs
  (paths without an Artifact tool); a failed check publishes nothing;
- the **verbatim check** (`drive-documents.md` § The verbatim check): any difference outside a
  placeholder stops it, the difference is shown, and nothing is logged, uploaded or sent for
  signature;
- a template whose title or first line says `DRAFT` or "pending lawyer review" gets the same gate as
  in `/create-contract`: the warning at the top of the card, and only a `test` run (named `TEST`,
  not logged, not e-signed) unless the practice has an approved copy (`/customise-playbook`);
- a new price or scope is what the advisor states for this client, shown on the card as theirs, not
  as a profile fee; it is never computed, rounded or discounted here.

Never write terms from scratch. Not legal advice. Signing happens outside Yellowtail: with an
e-sign connector present (detected by its tools), offer the request from the PDF (the Docs artifact's PDF export) on its own card;
otherwise "export to PDF and send through your e-sign tool".

### 5. Cards

```
### 1. Extension — Heatloop (Raise Now ends 21 Jan 2027; notice by 7 Jan 2027)
Client: crm/prospects.csv row "heatloop" · Won · project "Heatloop" (Northbank Advisory)
Dates from the timeline of "Series A 2027" (plan_end, extension_notice)
- Friday report block · 4 lines (below)
- Email · draft to Priya Shah · "Heatloop raise · continue or close?"
  Recommendation: continue — 3 firms in diligence, lead not yet in term sheet
- Month plan · in the email (or markdown in yt-raise-assets/clients/heatloop/)
- Terms · 15,000 DKK per month, rolling, 14 days' notice (signed proposal, 12 Oct)
- CRM · next_step "Founder decides on extension", next_step_on 2027-01-07
- Log · crm/activity.csv +1: 2026-12-31, heatloop, email, "Extension decision email drafted", Jack

### 2. Timeline — only if they extend (shown once the founder says yes)
- plan_end 2027-01-21 → 2027-02-21 · extension_notice → 2027-02-07 (note: "extended one month, Priya 6 Jan")
```

On approval: Gmail `create_draft` (never sent), the month plan, the addendum if approved, then the
CRM row (written back whole, only this row changed) and the activity line (`practice-folder.md` §
Reading and writing the files); the founder's answer, when it comes, is a `note` line of its own
("Extension: continue one month, Priya 6 Jan"). Card 2's
`update_milestone` only once the founder has said yes, with the reason as its note, so the history
shows why the plan moved.

## Output

Display: document — a private, Yellowtail-branded artifact; cards inline (`${CLAUDE_PLUGIN_ROOT}/references/display.md` §5). Yellowtail's reads draw nothing on the way; this output is the one thing shown (§ Only the answer is drawn).

The dates (and where each came from), the drafts, whether the addendum was reused, refilled or
new (or why there isn't one), the
milestones written, and what's left for the advisor, then the files changed
(`crm/prospects.csv: 1 row · crm/activity.csv: +1`).

## What comes next

- `/close-out` if they close; `/engagement-radar` to see the extension's instalments.
- `/client-update` to send the Friday report with the heads-up block.
- `/export-assets`, or "as a Word doc", for the addendum as a .docx.
