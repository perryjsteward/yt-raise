---
name: setup
description: Yellowtail Raise — Set up a fundraising advisor's practice in a folder - lay out the practice folder (profile, CRM of prospective clients as CSV, asset list, a folder per startup), build the Yellowtail Raise playbook and every asset it needs (kits, Snapshot and close-out templates, offer and kickoff decks, proposal, engagement letter, questionnaire, addendum, an index) as private artifacts in the practice's brand and show how to edit each, optionally connect the Yellowtail workspace where each signed client gets a project, then interview the advisor one question at a time for their profile (ICP, services, fees, booking links, tools, voice). Never puts the practice's own business in Yellowtail and never stops for a missing connection. Use the first time the practice plugin is used, or when the advisor says "set up my practice", "build my playbook", "connect Yellowtail", "update my fees", "change my ICP", "add my booking links", or runs this plugin's /setup.
argument-hint: "[profile | yellowtail | a profile section, e.g. \"fees\"]"
---

# Practice setup

Gets the practice ready to work from **its own folder** (Perry, 19 Oct 2026). The practice's business
— its profile, its CRM of prospective clients, its assets, every startup's research, proposal and
letter — is files in that folder (`practice-folder.md`). Yellowtail is only where signed clients get
their projects, and connecting it can wait.

1. **The folder**: `practice.md`, `crm/prospects.csv`, `crm/activity.csv`, `assets.csv`, `startups/`.
2. **The playbook and its assets**, built in the practice's brand and published as private
   artifacts the advisor can open and edit.
3. **Yellowtail** (optional): the workspace where each signed client becomes a project.
4. **The profile** (optional, resumable): the reference every other skill reads instead of guessing a
   fee, an ICP or a booking link.

**Setup never creates a Yellowtail project or pipeline for the practice**, and nothing in it stops
because a connector is missing: what can't be done now is listed with how to come back to it.
Run it once at the start; `/setup profile` (or `fees`, `links`, `icp`) changes the profile,
`/setup yellowtail` connects or changes the workspace, `/playbook` opens the assets later.

Read `${CLAUDE_PLUGIN_ROOT}/references/house-rules.md` first, then
`${CLAUDE_PLUGIN_ROOT}/references/practice-folder.md` (the folder, the CRM files, what Yellowtail is
for), `${CLAUDE_PLUGIN_ROOT}/references/assets.md` (**Output delivery**: the registry, titles, types,
**Editing the assets**) and `${CLAUDE_PLUGIN_ROOT}/references/practice-profile.md` (the profile's
template and rules).

## Tools

| Tool | For | Required |
| --- | --- | --- |
| The practice folder (read, write files) | `practice.md`, `crm/*.csv`, `assets.csv`, `startups/` | yes |
| Artifact (`list`, `read`, `publish`, `open`) | Publish, reuse and open the assets | for artifacts |
| `build_assets.py` (`check-updates`, `build`) | Build the assets in the practice's brand | yes |
| `whoami` | The Yellowtail workspaces the user can reach, to pick the practice's | optional |
| Gmail (search, read) | Learn the advisor's voice from a few sent emails | optional |
| Calendly `users-get_current_user`, `event_types-list_event_types` | Offer the advisor's own event types' booking URLs as the default answers | optional |

No `create_project` or `create_pipeline`: client projects are made by `/onboard-client`, when a
client signs.

## Steps

### 1. Orient, and lay out the folder

Look at the working folder first, before asking anything:

- **No working folder** (a claude.ai chat without one): say the practice's files need a folder that
  lasts — open one in the desktop app or Claude Code and run `/setup` there — and offer to build and
  open the assets meanwhile (step 3), which needs none.
- **No `practice.md`** → a new practice folder. Say what will be created here (one line per file) and
  create it on `approve`: `practice.md` from the profile template with every value `—`,
  `crm/prospects.csv` and `crm/activity.csv` with their header rows only, `assets.csv` with its
  header, an empty `startups/`. Never overwrite a file that is already there.
- **`practice.md` exists** → read it, `crm/`, `assets.csv`; this is a re-run. Create only what is
  missing (a deleted `crm/activity.csv` gets its header back), on the same kind of card.
- **An older practice in Yellowtail** (`whoami` lists a "Yellowtail Raise" project with a `# Yellowtail Raise profile`
  or `# Yellowtail Raise assets` note): offer once to copy them into `practice.md` and `assets.csv`, and its
  Clients deals into `crm/prospects.csv` (one row each: name, stage, next step, primary contact; their
  comments as `activity.csv` lines). Copy only; nothing in Yellowtail is changed or deleted.

Then pick where to start:

- `profile` or a section of it (`fees`, `links`, `icp`) → step 6, only that section.
- `yellowtail` → step 5.
- **Every asset already published** (`assets.csv`, else Artifact `list` by exact title) → don't
  rebuild: open the Playbook (step 4), then offer what is still to do (Yellowtail, the profile).
- Otherwise → step 2.

### 2. The practice's brand

The assets are built in the practice's brand. `.yt-raise/brand.json` in the working folder → use it.
None → ask once: "Build in your brand? Send your website and I'll take its colours, fonts and logo —
or reply `standard` for the Yellowtail Raise look." A website → follow `/brand-update`'s steps to write
`.yt-raise/brand.json`, then continue (it does not publish here: step 3 does). `standard` → build the
standard brand, and say `/brand-update` can change it later and republish everything.

### 3. Build and publish the assets

Exactly as `/playbook` steps 2, 5 and 6 and `assets.md` § Output delivery say: run
`build_assets.py check-updates`, list the Artifact types (Slides, Docs) and your artifacts, build with
`--formats html --publish-manifest` (and `--urls` from your rows of `assets.csv`), and publish each
entry — decks **from the Slides type** and documents **from the Docs type** where listed, so they can
be edited in place, never as plain HTML pages. Repoint and republish until
`build_assets.py check-links --urls yt-raise-assets/artifact-urls.json` prints `"ok": true`, and write
your rows of `assets.csv` (`by`: your name). An asset already published **by you**, of the right kind,
is reused; a teammate's row doesn't count for you (`assets.md` § Done means published, yours, and
every link works).

Without an Artifact tool: build locally once (`assets.md` § Without an Artifact tool) and give the
paths to `yt-raise-assets/playbook.html` and `index.html`.

### 4. Open them, and say how to edit

Only once step 3's link check has passed (never a local `.html` file when there is an Artifact tool),
open the Playbook artifact (Artifact `action: "open"`) and list the rest by name, grouped (Playbook &
kits · Templates · Decks · Documents). Then one short block on editing (`assets.md` § Editing the
assets):

- **Decks and documents** (Offer and Kickoff decks; Proposal, Engagement Letter, Onboarding
  Questionnaire, Extension Addendum): edit them right in the artifact. They are yours, and an update
  never overwrites an edited one without asking.
- **The playbook, kits and templates**: tell me what to change ("make the discovery script shorter",
  "our fee is per month") — it is saved as the practice's own version (`/customise-playbook`), so it
  survives plugin updates.
- **The brand**: `/brand-update <website>` restyles all of them at the same links.

### 5. Yellowtail: the practice's workspace (optional)

Yellowtail is where each signed client gets a project (`/onboard-client` makes it); nothing else of
the practice goes there. Ask once: "Connect Yellowtail now? It's where your clients' rounds will
live — one project per client. Fine to do later."

- **Connected** (`whoami` answers): show the workspaces where the user is `owner` or `admin`, the one
  with "Club" or the practice's name first, and ask which is the practice's. One → use it and say so.
  Record it in `practice.md`'s `## Yellowtail` section: `Workspace: <name> (<id>)`.
- **Not connected**, or `later`: record `Workspace: not connected`, and say in three lines how to
  connect when ready — an account (request access at https://www.yellowtail.club), the Yellowtail
  connector (`CONNECTORS.md`), then `/setup yellowtail`. Carry on to the profile; nothing waits on it.

Read existing `practice.md` files headed `# YT Raise profile` as normal. When saving the next
approved profile update, use `# Yellowtail Raise profile`; keep its contents and location. When
copying an older profile from Yellowtail, search both note titles.

### 6. Profile interview, one question at a time

Offer it, don't start it: "Next, your Yellowtail Raise profile — about 20 short questions (ICP, fees,
booking links, tools, voice). Proposals, prospecting and outreach read it. Start now, or later with
`/setup profile`?" A `later` ends the run here (Output, below).

A filled profile → this is an update: show the current profile in short form and ask what to change (or take the argument, e.g. `fees`), and ask only those questions. A profile whose **Fees**
has no **Pricing model** line (written before 0.5.0) gets that question asked whatever the update is,
and the line added. Several notes starting `# YT Raise profile` or `# Yellowtail Raise profile` (older versions saved a copy per
change): use the one with the latest `Updated:` date, as `practice-profile.md` says, and mention the
others. A profile with an old **Templates (Google Drive)** section: say the templates now ship with
the plugin, keep its output folder as **Documents in Drive**, and ask the booking-link and tools
questions it lacks. The profile's **Pipeline** line is the CRM's stages (`crm/prospects.csv`); the
default is Lead → Qualified → Proposal → Contract → Won · Lost.


Ask **one question per message**, and show the default or an example answer with it, so the
advisor can reply `yes`, type their own, or `skip`. Never send a form. Example:

```
Q4 of about 20 · Fees
Pricing model: fixed fee, retainer + success, or hybrid?
Default: fixed fee (one fee per track, paid in instalments, never a percentage of the round)
Reply `yes`, or say which.
```

Offer once, at the start, to read an uploaded rate card, proposal or website instead; read it
first, then ask only what it didn't say, each question showing what the document said as the
default. Keep the answers as you go and say how many questions are left.

The questions, in this order (`practice-profile.md` § The template has every line):

1. **Practice** — trading name, advisors, website, currency. The alternatives founders weigh them
   against (other advisors, platforms, doing it themselves): `/competitor-brief` starts there.
2. **Ideal client** — next round stage; sectors in; sectors out; geography; raise size; traction
   floor; how long since the last round; must-haves; deal-breakers; the signals that matter most
   (show the list in `${CLAUDE_PLUGIN_ROOT}/references/prospecting-signals.md` to pick from). One
   question each.
3. **Services** — what they sell (tracks or packages, one line each), then the phases a raise runs
   through, by name (fee instalments and the round's timeline are triggered by them). Yellowtail Raise's
   Raise Now and Raise Ready are the default answer.
4. **Fees, pricing model first.** The first question is always: **fixed fee, retainer + success, or
   hybrid?** Then only the lines that model needs (`practice-profile.md` § Fees), one at a time:
   - **fixed fee** — the fee per track, excl. or incl. VAT; the instalments, each an amount and a
     trigger (signing, the start of a named phase, or a date); the extension (amount, when it
     starts, notice).
   - **retainer + success** — retainer; success fee % (and whether it differs for investors the
     company brings); minimum fee; tail.
   - **hybrid** — the lines of both that apply.
   **`none` is a full answer** for retainer, success fee, tail, minimum fee and extension: record it
   and move on, without asking again or suggesting one. For a fixed fee the default answer for
   retainer, success fee and tail is `none`, shown for a `yes`. Then, for every model: exclusivity,
   term, expenses, payment terms, and any referral fee they pay. Read numbers back exactly as
   given; never suggest a "market" figure. Check the instalments add up to the fee and say so if
   they don't; don't adjust either.
5. **Booking links**, one question each: **Discovery (30 min)**, **Snapshot walkthrough (30 min)**,
   **Kickoff (90 min)**, **Close-out (30 min)**. Each answer is a Calendly link, a Google Calendar
   appointment-schedule link, or `none yet`. With Calendly connected, `users-get_current_user` and
   `event_types-list_event_types`, and show the event type whose name matches as the default
   (its `scheduling_url`, never an `api.calendly.com` URI). Record the URL as given; `none yet` is
   recorded as that, and the skills that send links then ask the founder for times instead. The
   Sales kit lists the event types worth creating (`${CLAUDE_PLUGIN_ROOT}/assets/html/sales-kit.html`,
   "Calendly event types").
6. **Tools** — which outreach and enrichment tool the practice uses: **Hunter** (inside Yellowtail
   today, with the workspace's own key), **lemlist** (being considered), **none**, or another, named.
   Then the e-sign tool for a separate engagement letter (DocuSeal, Docusign, SignNow, Jotform Sign,
   or none), and, if they keep client documents in Google Drive, the folder link for finished
   documents (or none). **No template questions**: the proposal, engagement letter, questionnaire,
   addendum and decks ship with the plugin, and the practice's own wording is `/customise-playbook`.
   Ask only whether they have a lawyer-approved engagement letter of their own (to load with
   `/customise-playbook`); the standard one is marked DRAFT, pending lawyer review.
7. **Track record and voice** — past raises they're happy to cite, each marked shareable /
   anonymised / no; tone; sign-off; phrases to avoid. With Gmail connected, offer to read 3–5 of
   their recent sent emails to a founder and summarise the voice; quote nothing private into the
   profile.

### 7. Profile card

Render the full profile in the template's shape as one card, with
every unanswered line shown as `—` and every line the model doesn't use as `none`. **Fees** opens
with the Pricing model line, as in the template:

```
## Fees
- Pricing model: fixed fee
- Fixed fee: Raise Now 65,000 DKK · Raise Ready 92,500 DKK (excl. VAT)
- Instalments: Raise Now 21,667 on signing · 21,667 at start of Outreach · 21,666 at start of Calls | Raise Ready 30,834 on signing · 30,833 at start of Warm-up · 30,833 at start of Outreach
  (adds up: 65,000 · 92,500)
- Extension: 15,000 DKK per month, rolling, starts after month 3 (Raise Now) or month 6 (Raise Ready); 14 days' notice before month end
- Retainer: none · Success fee: none (never a percentage of capital raised) · Tail: none
```

Below it, list **Gaps that will block later skills**: no fee lines or no **Pricing model**
(`/create-proposal` can't price), instalments that don't add up to the fixed fee, no ICP stage or
sector (`/prospect` can't score), booking links still `none yet` (`/discovery-prep`,
`/prospect-outreach` and `/onboard-client` will ask the founder for times instead), and an
engagement letter that is only the standard DRAFT (fine when the signed proposal is the engagement;
a lawyer-approved copy goes in with `/customise-playbook`).

On `approve`: write `practice.md` — the **whole** profile with the answers merged in, first line
`# Yellowtail Raise profile`, second `Updated: <today>`, the `## Yellowtail` section kept as step 5 left it.
An update card shows the changed lines as before → after; the file is changed in place, never copied.

## Output

Display: document — a private, Yellowtail-branded artifact; cards inline (`${CLAUDE_PLUGIN_ROOT}/references/display.md` §5). Yellowtail's reads draw nothing on the way; this output is the one thing shown (§ Only the answer is drawn).

- **The folder:** the files created (or "already there"), and the path of the practice folder.
- **The assets:** the opened Playbook and the list of assets — newly published or reused — and the
  editing block (step 4). Don't paste URLs: the artifact cards show them. Anything skipped (a type not
  available, no Artifact tool) is one line each.
- **Yellowtail:** the workspace recorded, or "not connected — `/setup yellowtail` when ready".
- **The profile:** "practice.md updated", the gaps list, or "profile: later (`/setup profile`)".

## What comes next

- `/playbook` to open the assets again (it reuses them; `/playbook update` rebuilds).
- `/customise-playbook` to change the process, scripts or templates; `/brand-update` for the brand.
- `/prospect` to find founders who fit (needs the profile's ICP).
- `/qualify` for leads already in your inbox.
