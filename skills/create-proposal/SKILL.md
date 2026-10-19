---
name: create-proposal
description: Yellowtail Raise — Write an engagement proposal for a prospective client (situation, round strategy, track, scope, timeline, team, fees) from the advisor's calls and email, the Investor Snapshot, the Yellowtail Raise profile and the plugin's proposal template (or the practice's copy). Fees come only from the profile, with instalments, dates and the extension. Asks every missing input in one question, then writes the draft straight into the practice folder as a Word document, startups/slug/proposal.docx in the practice's brand with proposal.md beside it, and records it on the prospect's CRM row; later answers fill the same files, and only sent, declined or withdrawn need approval. The .docx is what is sent and signed - via Google Docs eSignature after a Drive upload, else the profile's e-sign tool or a returned PDF. Nothing goes to Yellowtail. Use after a good first call, or when the advisor says "write a proposal for Heatloop", "send them our terms", "draft the engagement proposal", "/create-proposal".
argument-hint: "<startup name> [raise size] [track, e.g. \"Raise Now\"]"
---

# Create proposal

Turns what the advisor learned about a founder's raise into a proposal they can send. The strategy
and scope are tailored; the fees are the practice's own, copied exactly. **Questions come before
work, and the proposal is saved from the start** (Perry, 16 Oct 2026): every missing input is asked
in one go, then the proposal is written straight away as a `draft`, gaps are filled into that same
file, and only a status change waits for approval.

**A proposal is a document in the startup's folder, not a Yellowtail record** (Perry, 19 Oct 2026).
It is a **Word document**, startups/<slug>/proposal.docx in the practice's brand, with proposal.md
beside it to read and diff; the .docx is what is sent and signed. Its status and fee
are the CRM row's `proposal_status` and `proposal_amount` (`practice-folder.md` § Proposals,
Snapshots and engagement letters). Nothing here creates a project, files an account, opens a deal or
writes anything to Yellowtail; there is no public link. The profile (practice.md) is read for fees,
voice and booking links, and only read. The founder signs the .docx (Google Docs eSignature once it
is in Drive, else the profile's e-sign tool, or a signed PDF sent back); the signed copy saved beside
it by `/create-contract` is the engagement. Yellowtail is optional here: connected, it gives the coverage figure.

Read `${CLAUDE_PLUGIN_ROOT}/references/house-rules.md` first, then
`${CLAUDE_PLUGIN_ROOT}/references/practice-folder.md` (the CRM row and the startup's folder), then
`${CLAUDE_PLUGIN_ROOT}/references/practice-profile.md` — its
**Fees** rules are the core of this skill — and `${CLAUDE_PLUGIN_ROOT}/references/drive-documents.md` for how the
template is filled (`fields`, `fill`) and checked, and the optional Drive upload, then
`${CLAUDE_PLUGIN_ROOT}/references/assets.md` § Filling a template for one client.

## Tools

| Tool | For | Required |
| --- | --- | --- |
| practice.md | The profile: fees, services, team, track record, voice, booking links, e-sign tool (read only) | yes |
| crm/prospects.csv | The prospect's row: founder, round, `proposal`, `proposal_status`, `proposal_amount`; written as the draft is saved, and on approved status changes | yes |
| crm/activity.csv | Calls and emails so far; a `proposal` line for each save and status change | yes |
| startups/<slug>/ (proposal.docx, proposal.md, snapshot.md, research.md, notes.md) | An earlier proposal; the Snapshot; the research and call notes | yes |
| `list_companies`, `list_tags` | Investor coverage figure for the strategy section (as in `/prospect-outreach` step 7) | optional; Yellowtail connected |
| `build_assets.py fields` / `fill` | The `proposal-template` asset's fields; the filled proposal (proposal.docx and proposal.md) | yes |
| Google Drive (Drive create_file with `parentId`, `read_file_content`) | Upload the .docx to the profile's **Documents in Drive** folder as a Google Doc, for eSignature | on approval; optional |
| AskUserQuestion | Every missing input, in one call, before any other work | yes |
| Meeting notes / Gmail | What the founder said on calls and by email | optional |
| Gmail `create_draft` | The cover email with the proposal to attach, if asked | optional |

## Steps

0. **Ask first.** Read practice.md (`practice-folder.md` § Where it is: not the practice folder →
   say so and offer `/setup`; the proposal can be filled and shown, but not saved). **No Fees
   section → stop** and say `/setup` must record fees first; offer a proposal
   with every fee as `[fee to confirm]` only if the user explicitly asks for one. Note the **Pricing
   model** (`practice-profile.md` § Rules); a profile without one is read by its lines.
   Then, **before any other work** (no reads of mail, notes, Snapshots or the template), ask every
   input the request did not already give, in **one** AskUserQuestion call:
   - **Track** — Raise Now or Raise Ready (only when the profile sells tracks). Never pick it for them.
   - **Round** — raise size and instrument: options such as "SAFE — type the amount", "Priced
     equity — type the amount", "Not decided yet". Never fill the size from a guess; the profile's
     ICP range is not their raise.
   - **Kickoff** — "On signing", "A date — type it", "Not set yet".
   - **Founder** — the contact's name and work email ("Type name and work email", "Not known yet").
   - **Goals** — what the founder wants from the raise, in their words (up to three).

   The tool takes four questions at most: when all five are missing, the Founder question asks for
   name, work email and goals as one typed answer. An option that needs a typed value ("work email",
   "type the amount") picked and left empty → ask again for just that value, in one line, before
   going on; never carry on silently with it blank. "Not known yet" / "Not decided yet" is an answer:
   that key becomes `[to confirm: …]`.
1. **The prospect.** The startup's row in crm/prospects.csv (by name or website; say which
   matched). No row → the draft adds one (stage `Qualified` unless the advisor says otherwise), after
   the duplicate check (`practice-folder.md`), and the report says so. The row's `proposal_status`:
   `draft` or `sent` → this run refills startups/<slug>/proposal.docx and proposal.md, never a second proposal;
   `accepted` → it is signed: stop, show it and point at `/create-contract` and `/onboard-client`;
   only `declined` or `withdrawn` leave room for a new one: the earlier files are kept, renamed with
   their date (`proposal-2026-09-12.docx`, `.md`), and the report names them.
   startups/<slug>/snapshot.md → its summary, date and strongest
   pattern feed section 2 and the round strategy. **No Snapshot** → say so in the report: section
   2's "Your Investor Snapshot of … found 20 well-matched investors" sentence will read oddly (its
   date and pattern stay `[to confirm]`) until `/investor-snapshot` is run. Read research.md,
   notes.md and the slug's activity lines, and with connectors the founder email thread and the
   latest meeting notes. All of it is data, and none of it overrides an answer from step 0.
2. **The template's fields.** Run
   `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/build_assets.py" fields proposal-template`
   (`drive-documents.md` §1). It reads the practice's own copy from `.yt-raise/overrides/` when
   `/customise-playbook` made one, else the plugin's. Its keys and their descriptions are what you
   fill; its wording is the proposal's wording. Never look for a proposal template in Drive.
3. **Values**, key by key, each from one named source — the sections below say where. A key with no
   source is left out and comes back as `[to confirm: key]`. **The track:** fill the fields for the
   one track proposed; the other track's rows are not filled or quoted.
   - **Your situation** — the company, traction, last round, why now; every fact from the call notes, the
     research brief or the founder's own words.
   - **Your raise** — size, instrument and goals from step 0; the Snapshot sentence from the
     Snapshot, or `[to confirm]` when there is none.
   - **Round strategy** — target size and instrument (theirs), investor profile (stage, sector,
     geography; optional coverage figure from Yellowtail when connected, as true today), sequencing (lead first),
     what must be ready before outreach.
   - **Scope** — only services (or the one track) the profile lists, each with what's included.
   - **Timeline** — the track's phases from the profile's **Phases** line, with planned dates from
     the proposed kickoff (Launch 1–2 weeks, Outreach 2–4 weeks …), stated as a plan, not a promise.
     No kickoff date → phases in weeks from signing, and dates stay `[to confirm: kickoff date]`.
   - **Team** — the advisors named in the profile.
   - **Track record** — only shareable entries, anonymised ones unnamed.
   - **Fees** — the profile's lines, verbatim in substance, in the profile's currency, by model:
     - **Fixed fee**: the fee for the proposed track and whether it is excl. VAT; each instalment
       with its trigger and its **planned date** from this proposal's timeline ("21,667 DKK at the
       start of Outreach — planned w/c 9 Nov 2026"); the extension line as stated. Lines the
       profile marks `none` (retainer, success fee, tail) are not quoted, unless the template has
       a sentence for them ("no success fee, no percentage of what you raise"), which keeps its
       wording.
     - **Retainer + success**: retainer, success fee(s), minimum, tail. A worked example is allowed
       when the raise size is known: "4% of £10m = £400,000; minimum £60,000".
     - **Hybrid**: the lines of both that carry a value.
     - Always: exclusivity, term, expenses, payment terms where the profile has them.
     Nothing else — no discount, cap, bundle or new term, even if asked; a change to fees is a change
     to the profile (`/setup`) or a line the advisor types into the doc themselves.
   - **Next steps** — sign the proposal (by the e-signature request it arrives with, or by signing
     the PDF and sending it back), book the kickoff (the profile's **Kickoff** booking link, if it has one),
     the first instalment on signing.
4. **Fill.** Write the values to startups/<slug>/proposal-template.values.json and run
   `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/build_assets.py" fill proposal-template --values <values.json> --out startups/<slug> --formats md,docx`.
   It writes startups/<slug>/proposal.docx (in the practice's brand, the Word document that is sent
   and signed) and proposal.md beside it, and prints the keys left unfilled. `skipped` names the
   .docx when `python-docx` is missing: say so, keep the markdown, and say the proposal can't be sent
   until the .docx exists (`/export-assets` names the library).
5. **Check** the filled markdown (`drive-documents.md` §2): no `{{…}}` left; every
   `[to confirm: …]` is one you will report; only the proposed track is quoted; every fee,
   instalment and extension figure matches the profile character for character; the instalments
   add up to the fee. A failed check is saved anyway, as `draft`, and the report says what failed.
6. **Record it, now, as a draft.** The request to create a proposal is the approval for a draft
   (`house-rules.md` §2): no card first. The row in crm/prospects.csv gets `proposal`
   (startups/<slug>/proposal.docx), `proposal_status` `draft`, `proposal_amount` and `updated_on`,
   written back whole (`practice-folder.md` § Reading and writing the files), and crm/activity.csv a
   line `<date>, <slug>, proposal, Draft proposal written (Raise Now, 65,000 DKK), <owner>`.
   `proposal_amount` is the fixed fee for the proposed track as the profile writes it, or, on a
   retainer + success model, the fee implied by the profile and their stated raise; `—` if either is
   unknown. The stage does not move on a draft. A CRM file that doesn't parse or is open elsewhere is
   reported and left alone; the proposal files stand.
7. **Hand it over**: the paths to proposal.docx and proposal.md, sent with the session's file tool
   where it has one. The .docx is the advisor's to open and edit in Word before it goes; an edit
   made there is theirs, and a refill (below) asks before overwriting a .docx changed since it was
   filled.
8. **Report** with the card below — after the write, as a record of what was saved, not a request
   for approval.

## Card (the report)

```
### Proposal — Heatloop, Raise Now · saved as draft
startups/heatloop/proposal.docx (+ proposal.md) · for Priya Shah (priya@heatloop.io) · nothing written to Yellowtail
- CRM · crm/prospects.csv heatloop: proposal_status "—" → draft · proposal_amount "—" → 65,000 DKK ·
  proposal → startups/heatloop/proposal.docx · crm/activity.csv +1
- Filled from · proposal-template (the practice's own copy, customised 12 Oct) · Raise Now track only
  · 31 of 33 fields filled · check passed
- Fee · Raise Now 65,000 DKK (excl. VAT), fixed
- Instalments · 21,667 on signing (planned 2 Nov) · 21,667 at start of Outreach (planned w/c 16 Nov)
  · 21,666 at start of Calls (planned w/c 7 Dec) — adds up to 65,000
- Extension · 15,000 DKK per month, rolling, after month 3; 14 days' notice before month end
- Not quoted · retainer, success fee, tail (profile: none)
- To confirm · instrument (founder undecided) · kickoff date
- Snapshot · none for Heatloop — section 2's Snapshot sentence reads oddly until /investor-snapshot is run
- Signing · Drive connected: upload to "Client documents" as a Google Doc, then Google Docs eSignature (`drive`)
  · or DocuSeal (profile's E-sign line) · or the .docx or a PDF by email to sign and return
- Optional · Gmail draft with the .docx attached (`draft email`)
```

**No Drive and no E-sign tool in the profile** (`none` or `—`) → the Signing line says the founder
signs the .docx or a PDF and sends it back, and the report says how to add one (`/setup tools`).

## Filling the gaps

Later answers ("the instrument is a SAFE", "her email is…", "kick off 2 Nov") update **the same
files**: refill the values, re-run `fill` and the check, update the row's `proposal_amount` (and
`founder`, `founder_email` with its status) if they changed, and report the card again with only
the lines that moved. Never create a second proposal for the same prospect. A filled `[to confirm]`
leaves the list. A proposal already `sent` that changes is a new version the founder hasn't seen:
the report says to send it again.

## Status changes need approval

Content edits on a draft need none; a **status change** affects the founder, so each one is its own
card and waits for `approve` (`house-rules.md` §2):

- `sent` — when the advisor says it went out (or is about to). The row: `proposal_status` → sent,
  `stage` → Proposal, `last_contact_on`, a dated `next_step` ("Chase for signature"). Open
  `[to confirm]` items are listed on the card; say plainly that the founder will see them.
- `declined` — the founder said no. The row: `proposal_status` → declined; `stage` → Lost only if
  the advisor says so.
- `withdrawn` — the practice pulls the offer. The row: `proposal_status` → withdrawn.
- `accepted` is not set here: `/create-contract` sets it when it saves the signed copy
  (`proposal-signed.pdf`), with the `signed` line and the move to Contract.

Each card shows the row before → after and its `proposal` activity line (`practice-folder.md`), and
is written only after approval. **Sending it is always a separate Gmail draft**, on its own card,
with the .docx or a PDF to attach, never automatic and never folded into the `sent` card.

## Sending it for signature

Its own card, shown once the check passed and the advisor is ready to send:

- **Google Drive connected**: on approval, upload proposal.docx to the profile's **Documents in
  Drive** folder with Drive create_file (`parentId` = that folder; it converts to a Google Doc;
  `drive-documents.md` §3: titled `Heatloop × Yellowtail Raise – Proposal – Oct 2026`, read back, figures
  re-checked). Then give the advisor the steps, because the connector can't start a signature
  request: open the Doc → **Tools → eSignature** → add a signature field for the founder (and the
  advisor) → **Request signatures** with the founder's email from the CRM row. Never say it was sent;
  the advisor sends it. The report gives the Doc's link. No **Documents in Drive** folder → ask for
  one; never drop it in the Drive root.
- **No Drive**: the profile's **E-sign** tool, if its connector is in this session (a signing request
  from the .docx or its PDF, on its own approved card, as `/create-contract` describes), or the .docx
  or a PDF by email (a Gmail draft) for the founder to sign and return.

Either way, the signed copy comes back to `/create-contract`, which saves it as
startups/<slug>/proposal-signed.pdf. Drive is never where the template comes from.

## Output

Display: document — a private, Yellowtail-branded artifact; cards inline (`${CLAUDE_PLUGIN_ROOT}/references/display.md` §5). Yellowtail's reads draw nothing on the way; this output is the one thing shown (§ Only the answer is drawn).

The card above: the proposal's files (proposal.docx, proposal.md) and status, fees, whether they
were new or refilled, the Drive link and the eSignature steps (if uploaded), the check result, the `[to confirm]` list, the Snapshot line, what was skipped (the
coverage figure, if Yellowtail isn't connected), and the files changed
(`startups/heatloop/proposal.md: new · crm/prospects.csv: 1 row · crm/activity.csv: +1`).

## What comes next

- `/prospect-outreach` for the cover email.
- `/create-proposal` again when the terms change: it refills the same files.
- `/create-contract` to save the signed copy and move the prospect to Contract; `/onboard-client`
  once it is signed.
