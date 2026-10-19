# The Yellowtail Raise profile

The Yellowtail Raise profile is the advisor's own reference: who they want as clients, what they sell, what
they charge, how founders book time with them, which tools they use and how they sound. `/setup` writes it (its second part, after the playbook and assets), and every
other skill in this plugin reads it before doing anything. **No skill guesses what the profile
leaves empty.** A fee that isn't in the profile is not quoted, an ICP field that isn't in the
profile is not scored, and a booking link that isn't listed is never made up.

## Where it lives

- **`practice.md` at the root of the practice folder** (`practice-folder.md`), a plain markdown file
  the advisor can open and edit. Its **first line is always `# Yellowtail Raise profile`**, the second
  `Updated: YYYY-MM-DD`. Existing files headed `# YT Raise profile` remain valid: read them
  normally, and use `# Yellowtail Raise profile` the next time `/yt-raise:setup` saves an approved update.
  It is no longer a Yellowtail note (Perry, 19 Oct 2026): nothing about the
  practice's own business is kept in Yellowtail.
- **Reading it.** Read the whole file before doing anything. No `practice.md` → no profile: say so,
  offer `/setup profile`, and carry on only with what needs no profile line.
- **Changing it.** Only `/setup` writes it: the **whole** file with the changes merged in and today's
  date on the `Updated:` line — the file is the whole truth, and a line missing from it is a line the
  advisor removed. When the advisor corrects something mid-task ("our tail is 18 months now"), the
  skill uses it for this run and offers `/setup <section>` to save it.
- **The advisor edits it too.** Lines they changed by hand are read as written; a line that no
  longer parses (a fee with no amount) is reported and treated as `—`.
- **An older profile in Yellowtail** (a "YT Raise profile" or "Yellowtail Raise profile" note on the old practice project, before 0.12.0):
  `/setup` offers once to copy it into `practice.md`, then reads only the file.

## The template

Write the profile in exactly this shape. Leave a line's value as `—` when the advisor didn't give
one; never fill it from research or from what advisors "usually" charge. The example values in
**Practice**, **Services** and **Fees** are Yellowtail Raise's own (real); the ICP, booking links, track
record and voice lines are illustrations.

```markdown
# Yellowtail Raise profile
Updated: 2026-10-10

## Practice
- Name: <trading name>
- Advisor(s): <name, title> · <name, title>
- Website: <url>
- Pipeline: Lead → Qualified → Proposal → Contract → Won · Lost (the CRM's stages, `crm/prospects.csv`)
- Currency: DKK
- Alternatives founders weigh us against: <named advisors, platforms, "doing it themselves" or —>

## Ideal client (ICP)
- Stage (round they'd raise next): Seed · Series A
- Sectors: Climate tech · B2B SaaS
- Sectors excluded: Crypto · Consumer hardware
- Geography (where the company is based): United Kingdom · Ireland · Nordics
- Raise size: £2m–£10m
- Traction floor: £500k ARR, or a signed pilot with a named customer
- Last round: 12–30 months ago
- Must have: no advisor already engaged · a founder who will run the process with us
- Deal-breakers: pre-product · raising from friends and family only
- Signals we weight most: last round 18–24 months ago · hiring a finance lead · founder posting about the raise

## Services
- Raise Now: about 6–9 weeks of active raising; plan length 3 months
- Raise Ready: about 6 months; adds a Readiness Sprint and a Warm-up before the raise
- Phases: Raise Now = Launch (1–2 weeks) → Outreach (2–4 weeks) → Calls (2 weeks) → Negotiation (about 2–3 days) | Raise Ready = Readiness Sprint → Warm-up → Launch → Outreach → Calls → Negotiation
- Other: <one line or —>

## Fees
- Pricing model: fixed fee
- Fixed fee: Raise Now 65,000 DKK · Raise Ready 92,500 DKK (excl. VAT)
- Instalments: Raise Now 21,667 on signing · 21,667 at start of Outreach · 21,666 at start of Calls | Raise Ready 30,834 on signing · 30,833 at start of Warm-up · 30,833 at start of Outreach
- Extension: 15,000 DKK per month, rolling, starts after month 3 (Raise Now) or month 6 (Raise Ready); 14 days' notice before month end
- Retainer: none
- Success fee: none (never a percentage of capital raised)
- Tail: none
- Minimum fee: none
- Exclusivity: <terms or —>
- Term: 3 months (Raise Now) · 6 months (Raise Ready), then the extension
- Expenses: <terms or —>
- Payment terms: <days or —>
- Referral fee (to whoever refers a client): <terms or —>
- Notes: <anything else the advisor wants every proposal to say>

## Booking links
- Discovery (30 min): <Calendly or Google Calendar appointment-page URL, or none yet>
- Snapshot walkthrough (30 min): <URL or none yet>
- Kickoff (90 min): <URL or none yet>
- Close-out (30 min): <URL or none yet>

## Tools
- Outreach and enrichment: <Hunter (in Yellowtail) · lemlist · none · other, named>
- E-sign (for a separate engagement letter): <tool, e.g. DocuSeal, or none>
- Documents in Drive: <folder link for finished client documents, or none>
- Engagement letter: <the practice's own lawyer-approved copy, via /customise-playbook · standard asset (DRAFT, pending lawyer review) · none — the signed proposal is the engagement>

## Yellowtail
- Workspace: <name (id) — where each signed client gets a project · not connected>

## Track record (only what the advisor states, and may be shared)
- <Client or "a Series A climate company" if anonymised> · <round, amount, year> · <shareable: yes / anonymised / no>

## Voice
- Tone: <direct, warm, no jargon, British spelling…>
- Sign-off: <how they sign emails>
- Never say: <phrases they dislike>
- Sample emails: <2–3 short sent emails pasted or summarised, or "learned from Gmail on 2026-10-10">
```

### Templates are the plugin's assets, not Drive files

The profile no longer lists templates (Perry, 15 Oct 2026). The proposal, engagement letter,
onboarding questionnaire, extension addendum, kickoff deck, close-out report and Snapshot are the
plugin's own assets (`${CLAUDE_PLUGIN_ROOT}/references/assets.md`), or the practice's own copies made
with `/customise-playbook` in `.yt-raise/overrides/`. Skills fill them with `build_assets.py fields`
and `fill`, never by copying a Google Doc: the Drive connector can copy a Doc but cannot type into
one. Drive is optional, a place to upload a finished .docx or PDF and to read a client's own
documents (`drive-documents.md`). A profile written before 0.7.0 may still carry a "Templates
(Google Drive)" section; skills ignore its template lines, keep its output folder as **Documents in
Drive**, and `/setup` drops the rest on its next update.

### Fees for a retainer + success practice

The **Pricing model** line comes first and decides which other lines the profile carries. A
practice on retainer and success fee writes those lines and sets the fixed-fee ones to `none`:

```markdown
- Pricing model: retainer + success
- Fixed fee: none
- Instalments: none
- Extension: none
- Retainer: £5,000 per month, minimum 3 months, credited against the success fee
- Success fee: 4% of capital raised from investors we introduce; 2% from investors the company brings
- Tail: 12 months after termination, for investors we introduced
- Minimum fee: £60,000
- Term: 6 months, then rolling with 30 days' notice
```

A **hybrid** practice writes both sets that apply (for example a fixed fee in instalments plus a
success fee and tail) and `none` for the rest.

## Rules for using it

- **The pricing model decides what is read.** `fixed fee` → Fixed fee, Instalments, Extension;
  `retainer + success` → Retainer, Success fee, Minimum fee, Tail; `hybrid` → whichever of those
  lines carry a value. A profile with no **Pricing model** line (written before 0.5.0) is read by
  its lines: a Retainer or Success fee value means retainer + success. `/setup fees` adds the line.
- **`none` is a value, and it means the line is never quoted.** "Success fee: none" is not a gap
  and never becomes `[fee to confirm]`; the line simply doesn't appear in a proposal or a letter,
  except where the template has a slot for it (a letter that says "no success fee is payable"
  keeps saying so). `—` is the gap; `none` is the answer.
- **Instalment triggers are events**, one of: **signing** (the proposal on its link, or a separate
  engagement letter), **the start of a named phase** (one of the phases in **Services**, e.g. "start of Outreach"), or **a date**.
  Each instalment is an amount and its trigger, in the order written. The instalments must add up
  to the fixed fee (21,667 + 21,667 + 21,666 = 65,000); if they don't, say so and use neither
  figure until `/setup` corrects it — never adjust one to fit.
- **Resolving an instalment's date.** Signing → the `signed` line in `crm/activity.csv` for the
  startup (the date the signed proposal or letter came back, saved beside it in `startups/<slug>/`).
  A phase start → in this order: the phase start recorded on the
  client's round timeline (the `outreach_start` or `calls_start` milestone, `doneOn` if done, else
  `dueOn` shown as planned); a dated line in `crm/activity.csv` ("Outreach started
  2026-11-03"); the client round pipeline's event log (`list_history`: the first outreach move for
  Outreach, the first meeting stage for Calls); the timeline in the signed proposal, shown as
  **planned**. Nothing recorded → the date is "waiting for Outreach to start", never a guess. A
  proposal, which has no signing yet, shows each date as planned from its own proposed timeline.
- **Dates live on the round's timeline.** An engagement's dates (kickoff, launch, outreach start,
  calls start, plan end, extension notice) are milestones on the client's round pipeline
  (`list_milestones { pipelineId }`), the one place they are kept. Skills quote the timeline; they
  write to it (`create_milestone`, `update_milestone`) only on an approved card, and a reschedule
  is kept in the pipeline's history with its note. A milestone that is missing is worked out as
  below, shown as "from the proposal" or "planned", and offered as a card to write.
- **Plan end and extension.** Plan end = the kickoff date plus the plan length (3 months Raise Now,
  6 months Raise Ready); the extension notice = plan end minus the notice (14 days for Yellowtail Raise, or
  the signed proposal's or letter's own). The kickoff date is the `kickoff` milestone, else the
  signed proposal's or letter's start date, else the kickoff meeting in `crm/activity.csv`. The
  extension, if the profile has one, runs month by month after plan end, each month invoiced at the
  stated amount, and ends with the stated notice before a month end.
- **Fees are copied, never computed into new terms.** A proposal may show the arithmetic the profile
  implies ("4% of £5m is £200,000, above the £60,000 minimum"), with the inputs on the card. It may
  not discount, round, bundle or invent a fee the profile doesn't state. Missing fee line → the
  proposal says `[fee to confirm]` and the skill lists it. A fixed fee needs no arithmetic on the
  raise: the fee, its instalments and the extension are quoted as the profile states them, for the
  one track proposed.
- **Booking links are quoted as written.** A skill puts the URL the profile gives for that meeting
  into an email; `none yet` means the email asks the founder for times instead, and no link is
  invented. With Calendly connected, a skill may create a single-use link for the same event type
  (matched by name with `event_types-list_event_types`) only after its card is approved.
- **Tools name tools, not accounts.** A skill uses the e-sign tool only if its connector is present
  in the session (detect it by its tools). The outreach and enrichment line says what to suggest:
  "Hunter (in Yellowtail)" means `find_email` and `verify_email`; anything else is named, never
  assumed connected.
- **Track record is quoted as written**, including its "shareable" marker. "No" means it is never
  used in anything that leaves the advisor; "anonymised" means the client is never named.
- **The ICP is what scoring uses**, field by field (`prospecting-signals.md` § Scoring). An empty
  ICP field scores nothing either way; say it was skipped.
- **Voice is guidance, not content.** Sample emails shape tone; facts in them are not reused.
