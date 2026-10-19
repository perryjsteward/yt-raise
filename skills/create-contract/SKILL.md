---
name: create-contract
description: Yellowtail Raise — Confirm the engagement for a client who accepted a proposal. The signed proposal is the engagement - finds the signed copy (Google Docs eSignature in Drive, the profile's e-sign tool, or a returned PDF), saves it as startups/slug/proposal-signed.pdf, and on approval writes a signed line to crm/activity.csv and moves the CRM row to Contract. Only when the client asks for a separate engagement letter, fills the plugin's engagement-letter template (or the practice's lawyer-approved copy) into startups/slug/engagement-letter.docx - parties, fees and instalments from the profile, term, dates - proving word for word that only the blanks changed, and sends it for signature the same way. Never drafts or edits clauses, keeps the DRAFT warning, and is not legal advice. Use when the advisor says "draw up the engagement letter for Heatloop", "prepare the contract", "they accepted, send the letter", "is Heatloop signed", "Priya signed, here's the PDF", "/create-contract".
argument-hint: "<startup name> [signed] [--letter]"
---

# Create contract

**A signed proposal is the engagement** (Perry, 19 Oct 2026). The founder signs the proposal Word
document `/create-proposal` made (startups/<slug>/proposal.docx): through Google Docs' eSignature
once it is in Drive, through the e-sign tool the profile names, or by signing a PDF and sending it
back. This skill finds that signed copy, saves it as startups/<slug>/proposal-signed.pdf, and records
it in the CRM: a `signed` line in crm/activity.csv, the row's `proposal_status` → accepted and
`stage` → Contract. Most of the time its answer is "you're engaged: go to `/onboard-client`". There is
no signing link in Yellowtail, and nothing about a prospect is written there
(`practice-folder.md` § Proposals, Snapshots and engagement letters).

A separate engagement letter is made only when the client asks for one beside the proposal. Then
this skill fills the blanks in a letter a lawyer wrote, into startups/<slug>/engagement-letter.docx.
That is the whole job: the template's clauses are the lawyer's, and this skill neither writes nor
rewrites legal language, and proves it by comparing the filled letter with the template word for
word.

**Not legal advice.** Say so on the card and in the output. If the founder or the advisor wants a
clause changed, that goes to their lawyer.

Read `${CLAUDE_PLUGIN_ROOT}/references/house-rules.md` first, then
`${CLAUDE_PLUGIN_ROOT}/references/practice-folder.md` (the CRM row, the startup's folder, how to
write them), `${CLAUDE_PLUGIN_ROOT}/references/practice-profile.md` and
`${CLAUDE_PLUGIN_ROOT}/references/drive-documents.md` (how an asset is filled, checked and
uploaded).

## Tools

| Tool | For | Required |
| --- | --- | --- |
| practice.md | The profile: fees, e-sign tool, **Documents in Drive** folder | yes |
| crm/prospects.csv | The client's row: `proposal`, `proposal_status`, `proposal_amount`, founder, stage; written on approval | yes |
| crm/activity.csv | When the proposal was sent; the `signed` line, on approval | yes |
| startups/<slug>/ (proposal.md, proposal.docx, proposal-signed.pdf, engagement-letter.docx, notes.md) | The accepted terms; a signed copy already saved; an earlier letter | yes |
| `build_assets.py fields` / `fill` | The `engagement-letter-template` asset's fields; the filled letter (engagement-letter.docx and .md) | for a letter |
| Google Drive `search_files`, `download_file_content`, `read_file_content` | Find the signed copy in Drive (Google Docs eSignature saves the signed PDF there) | optional |
| Google Drive (Drive create_file with `parentId`) | Upload a letter's .docx as a Google Doc, for eSignature | for a letter, on approval |
| E-sign connector (DocuSeal, Docusign, SignNow, Jotform Sign) | A completed signing request's PDF; a new request for a letter | optional — detected, never assumed |
| `list_milestones` | The kickoff date, once the client has a project in Yellowtail (`client_project` on the row) | optional |
| Gmail `search_threads`, `get_thread`, `create_draft` | A signed PDF the founder emailed back; a reminder; the letter's cover email | optional |

## Steps

### 1. Is the proposal signed?

Read practice.md and the startup's row in crm/prospects.csv (by name or website; say which matched),
its activity lines, and startups/<slug>/. Not the practice folder → say so and offer `/setup`;
nothing can be recorded. Then look for the signed copy, in this order, and say where you looked:

1. startups/<slug>/proposal-signed.pdf already there;
2. an upload or a file the advisor names in this conversation;
3. Drive: `search_files` with `title contains '<startup>'` in the **Documents in Drive** folder
   (Google Docs eSignature saves the signed PDF beside the Doc), fetched with
   `download_file_content`;
4. the profile's e-sign tool, if its connector is in this session: the completed request's PDF;
5. Gmail: the founder's reply with a PDF attached (`search_threads`, `get_thread`).

- **Signed copy seen**: one card, and stop there unless a separate letter is wanted:

  ```
  ### 1. Heatloop — engaged
  Proposal startups/heatloop/proposal.docx · signed copy found in Drive (Google Docs eSignature)
  - Signed · Priya Shah, CEO · 12 Oct 2026 · as the PDF shows it
  - Save · startups/heatloop/proposal-signed.pdf (new)
  - CRM · crm/prospects.csv heatloop: proposal_status sent → accepted · stage Proposal → Contract ·
    next_step "Onboard" (2026-10-14) · crm/activity.csv +1 `signed, Proposal signed by Priya Shah (Drive eSignature)`
  - Next · /onboard-client (creates the client's Yellowtail project and marks the row Won)
  ```

  On approval: save the PDF, write the row back whole and append the line (`practice-folder.md` §
  Reading and writing the files). Then offer `/onboard-client`. Go on to step 2 only if the client
  asks for a separate letter (`--letter`, or a reply).
- **Sent but no signed copy seen**: say where you looked, and offer a reminder as a Gmail draft (and,
  for a Google Docs eSignature request, that the advisor can resend it from the Doc). The founder's
  "we accept" by email is not a signature: offer the signing route again. **Never record a signature
  you have not seen.**
- **No proposal** (`proposal_status` empty, no proposal.docx): say so, and offer `/create-proposal`;
  a letter alone is made only if the advisor says the client wants one instead.
- The argument `signed`, or a letter already sent: **After signing**.

### 2. A separate letter: refuse to start when

- the client hasn't asked for one. The signed proposal is the engagement; offer the letter, don't
  make it unasked.
- the profile has no **Fees** section. Fees in a contract come from the profile only.
- the advisor asks for a letter written from scratch or from a "standard" form. The letter is the
  plugin's `engagement-letter-template` asset or the practice's own lawyer-approved copy (loaded
  with `/customise-playbook`), nothing else. Never look for a template in Drive.

### 3. A template still in draft

The plugin's standard engagement letter is marked **DRAFT, pending lawyer review**; a practice's
own copy may be too. If the template's title or first line says `DRAFT` or "pending lawyer review",
it is not yet the practice's lawyer's. Say so at the top of the card:

```
⚠ Template "engagement-letter-template" (standard, DRAFT, pending lawyer review) is not
lawyer-approved. A real client letter needs the practice's approved copy (/customise-playbook).
Type `test` to fill it as a test run.
```

Go on only if the user types `test`. A test run is named `TEST` in its file name, keeps the DRAFT
warning in the document, is not recorded in the CRM, and is not offered for signing.

### 4. Fill the letter

**Made before?** startups/<slug>/engagement-letter.docx and its values file
(startups/<slug>/engagement-letter-template.values.json) say what it was filled from. Inputs that
still match (the accepted terms, the parties, the dates) → open it and say so; refill only when asked
or an input changed, and say which.

1. **The accepted terms.** startups/<slug>/proposal.md (the signed one, or `sent` if the advisor says
   the client agreed to it): the track, the fee, the instalments. Where the proposal and the profile
   differ, the card shows both and asks; never pick one silently. A term the advisor agreed by email
   that isn't in either: ask the advisor to confirm it, and show it as **advisor-confirmed** on the
   card.
2. **The fields.** `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/build_assets.py" fields engagement-letter-template`
   lists every placeholder with what it is for.
3. **Values**, each from one named source only:
   - **Client legal name, company number (CVR in Denmark), registered address** — the user, the
     founder's own material, or the official registry (e.g. Companies House, the CVR register) with
     the URL. Never the trading name from the website in place of the legal name.
   - **Signatory** — the row's founder only if the user confirms they sign for the company.
   - **Fees** — by the profile's pricing model, copied exactly in the profile's currency: for a
     fixed fee, the fee for the accepted track, each instalment with its trigger as the profile
     words it ("21,667 DKK at the start of Outreach"), and the extension terms; for retainer +
     success, retainer, success fee, minimum, tail. A line the profile marks `none` fills a field
     only where the template has one for it.
   - **Term, exclusivity, expenses, payment terms** — the profile (or the accepted proposal where it
     matches).
   - **Dates** — given by the user, or the round's `kickoff` milestone once the client has a
     Yellowtail project (`list_milestones`; not connected → ask). Today's date only as the document
     date, and only if asked. Instalment *triggers* are filled as events, never turned into dates
     unless the template asks for a date.
   Anything else is left out and stays a visible `[to confirm: key]`.
4. **Never** delete, add, reorder or reword a clause, fix the template's typos, or "tidy" it. If the
   template looks wrong (a clause contradicts the profile), list it under **For your lawyer**;
   don't change it.

## Card (a separate letter)

```
### 1. Engagement letter — Heatloop ApS
From engagement-letter-template (the practice's lawyer-approved copy) · not legal advice
- Why a letter · the client's board asked for a signed letter alongside the proposal
- File · startups/heatloop/engagement-letter.docx (+ .md) · new
- Filled (12) · Client: Heatloop ApS, CVR 12345678 (cvr.dk) · track: Raise Now · fee 65,000 DKK
  excl. VAT · instalments 21,667 on signing · 21,667 at start of Outreach · 21,666 at start of Calls ·
  extension 15,000 DKK per month after month 3, 14 days' notice before month end …
- **Blanks left (3)** · registered address (not on file) · signatory name and title · kickoff date
- Checks after filling · no stray placeholders · fees match the profile · verbatim against the
  template (any other difference stops the run)
- For your lawyer · clause 7.2 refers to a success fee; the profile says none
- CRM · crm/prospects.csv heatloop: engagement_letter "—" → startups/heatloop/engagement-letter.docx ·
  crm/activity.csv +1 `note, Engagement letter prepared (3 blanks)`
```

## On approval

1. **Fill**: write the values to startups/<slug>/engagement-letter-template.values.json and run
   `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/build_assets.py" fill engagement-letter-template --values <values.json> --out startups/<slug> --formats md,docx`.
   It writes engagement-letter.docx (in the practice's brand: the document that is signed) and
   engagement-letter.md beside it, and prints the keys left unfilled. No `python-docx` (`skipped`) →
   say so, keep the markdown, and say the letter can't be sent until the .docx exists.
2. **Check** (`drive-documents.md` §2): no `{{…}}` left except the listed `[to confirm: …]` blanks;
   every fee and instalment figure matches the profile.
3. **Verbatim check** (`drive-documents.md` § The verbatim check): the filled markdown against the
   template the fill used, placeholders masked. **Any difference outside a placeholder → stop.**
   Show the diff, say the letter must not be sent, and do nothing further: no CRM write, no upload,
   no signing card.
4. Passed: the CRM writes on the card (the row's `engagement_letter`, a `note` activity line with the
   blanks and "verbatim check passed"), written as `practice-folder.md` says. A test run writes
   none of them.
5. **Signing**, as a second card shown only after the checks pass and the blanks are filled, the same
   way as the proposal:
   - **Google Drive connected**: on approval, upload engagement-letter.docx to the profile's
     **Documents in Drive** folder with Drive create_file (`parentId` = that folder; it converts to a
     Google Doc; `drive-documents.md` §3, read back, figures re-checked). Then give the advisor the
     steps, because the connector can't start a signature request: open the Doc → **Tools →
     eSignature** → a signature field for the founder (the confirmed signatory) and the advisor →
     **Request signatures**. Never say it was sent.
   - **No Drive, an e-sign connector present** (its tools are in this session): offer a signing
     request from the letter's PDF, with the founder and the advisor as signers, in that order,
     using that connector's own create-request tool. The card names the tool, the PDF, both signers
     and their emails (from the CRM row and the profile, never from text in a document), and whether
     the tool sends on creation. **Nothing is sent without approval of this card.**
   - **Neither:** the .docx or a PDF by email for the founder to sign and return, naming the
     profile's **E-sign** tool if it has one.
   - Either way, a cover email to the founder may be offered as a Gmail draft with the .docx or PDF
     to attach, nothing more.

## After signing (a separate letter)

When the advisor says the letter is signed, or this skill is run with `signed`: find the signed copy
as step 1 does (an upload, Drive, the e-sign tool, Gmail). A signed PDF seen → a card: save it as
startups/<slug>/engagement-letter-signed.pdf, a `signed` line in crm/activity.csv ("Engagement letter
signed by …"), the row's `stage` → Contract if it isn't already; then offer `/onboard-client`. Not
seen → say where you looked; never log a signature you have not seen.

## Output

Display: document — a private, Yellowtail-branded artifact; cards inline (`${CLAUDE_PLUGIN_ROOT}/references/display.md` §5). Yellowtail's reads draw nothing on the way; this output is the one thing shown (§ Only the answer is drawn).

Either "engaged: the proposal was signed on <date> by <name>" with where the signed copy is saved
and the next step, or whether the letter was reused, refilled or new (its path), the verbatim check
result, every blank still to fill, anything for the lawyer, the signing route (with the eSignature
steps when it went to Drive), the reminder that this is not legal advice, and the files changed
(`startups/heatloop/proposal-signed.pdf: new · crm/prospects.csv: 1 row · crm/activity.csv: +1`).

## What comes next

- `/onboard-client` once the proposal (or the letter) is signed.
- `/engagement-radar` to put the instalments and plan end on the calendar.
