# Yellowtail Raise

**Yellowtail Raise** (`yt-raise`, commands `/yt-raise:…`) is the managed fundraising service we sell to
founders, built on **Yellowtail Club** (`yt`) like an agency running on the platform. This plugin
helps the team find and win clients: prospect for founders about to raise, qualify leads, pitch the
service, prepare Investor Snapshots, proposals and contracts, then onboard signed clients and
manage delivery, reporting, extensions and close-out. The SOP, playbook and assets belong to
Yellowtail Raise. Yellowtail Club provides the core MCP skills for managing each client's round.
Where a skill says "the practice" or "the advisor", read Yellowtail Raise and whoever is running it.

**The practice runs from a folder; clients run in Yellowtail** (Perry, 19 Oct 2026). Open the
practice's folder in Claude Code or the desktop app. In it, `practice.md` is the **Yellowtail Raise profile**
(ideal client, services, fees, booking links, tools, voice) that every skill reads, so none of them
guesses a fee or an ICP; `crm/prospects.csv` is the CRM of startups being courted, a row each, with
`crm/activity.csv` as its log; `assets.csv` lists the playbook's artifacts; and `startups/<slug>/`
holds each startup's research, Snapshot, proposal and engagement letter. They are plain files: open
them in a spreadsheet or an editor and change them by hand. `/setup` lays the folder out, builds the
playbook and its assets, and asks for the profile. **Yellowtail** holds only signed clients: one
workspace for the practice, one project per client, made by `/onboard-client`, where the `yt` plugin
runs the round and `/client-health`, `/engagement-radar` and the other delivery skills read it.
Connecting it is optional until the first client signs. Details: `references/practice-folder.md`.

## Commands

The skills refer to commands by their short name (`/prospect`). Claude Code shows them with the
plugin's name in front: `/yt-raise:prospect`. Both plugins have a `/setup`; in these
skills it means this plugin's (`/yt-raise:setup`), and the other is `/yt:setup`.
Outreach to founders you want as clients is `/prospect-outreach` here; outreach to investors is
`/yt:outreach draft`. The weekly report to a client founder is `/client-update` here (it moved from
`yt` in 0.7.0).

| Command | Does |
| --- | --- |
| `help` | Ask in your own words ("they signed, now what?"); get the best command across both plugins, filled in, with what it needs first and what comes after |
| `setup` | Builds the playbook and every asset it needs as private artifacts in your brand, opens them and shows how to edit them; then, optionally, interviews you one question at a time for the Yellowtail Raise profile (ICP, fees, the four booking links, tools, voice) and saves it. Never creates a project or pipeline |
| `prospect` | Finds startups likely to raise soon that fit your ICP; ranked with evidence; adds approved ones to the practice CRM, with founders and evidence in the startup folder |
| `research-prospect` | A brief on one startup: founders, rounds, investors, traction, likely next round, why now, fit score |
| `qualify` | Scores inbound leads against the ICP and recommends pursue, nurture, refer or decline; updates the prospect CRM row |
| `discovery-prep` | Before a discovery call: the brief on the startup plus the Sales kit's discovery guide filled in for this founder, with your booking link and the Snapshot offer |
| `prospect-outreach` | Outreach to founders you want as clients, in your voice, as Gmail drafts logged in the practice CRM; post-event follow-ups offer the free Investor Snapshot |
| `investor-snapshot` | The Investor Snapshot from a URL (and a deck): 20 investors with fit, a dated recent deal, the partner and warm path, three deck issues; filled from the Snapshot template into the startup folder; shared as a document on approval |
| `create-proposal` | The engagement proposal for one track, filled from the plugin's proposal template, fixed fee and instalments only from your profile. Asks every missing input first, fills a Word document in the startup folder, and updates the CRM on approval; send for signature through Google Docs eSignature or your signing tool |
| `create-contract` | Checks the signed proposal, saves the signed PDF in the startup folder and updates the CRM: that is the engagement. Only when a client wants a separate letter, fills the engagement letter template as a .docx, clauses verbatim, every blank listed, marked DRAFT pending lawyer review; not legal advice |
| `create-asset` | Credentials one-pager, case study or tailored capabilities deck, from facts you've stated |
| `onboard-client` | On signature: mark the practice CRM row Won, then `/yt:setup project`, `/yt:setup user` (Yellowtail emails the invite), `/yt:pipeline create` with the round's Timeline and the Snapshot's investors as deals, and the welcome email with the onboarding questionnaire attached and the founder-voice ask |
| `kickoff-prep` | The kickoff pack: 90-minute agenda, the timeline from the round's milestones, questionnaire gaps, deck first read, and the kickoff deck filled for the client (.pptx and HTML); `--recap` drafts the recap email |
| `client-update` | The Friday report to the client founder: where the plan stands on the round's Timeline, the week's numbers, call analysis, next week and what you need; the renewal heads-up near plan end; a Gmail draft |
| `extension` | When a plan is ending (dates from the round's Timeline): the Friday-report heads-up, the decision email and the month plan; the Extension addendum filled as a .docx if price or scope changes |
| `close-out` | The close-out report filled from the template (totals, timeline, funnel, feedback, warm investors), the pipeline as CSV, the close-out email with a booking link and the testimonial and referral ask |
| `tier-prospects` | Re-scores the whole prospect book in the practice folder's CRM by ICP fit and timing into tiers A/B/C with evidence; updates CRM rows and activity on approval |
| `client-health` | Health of one engagement or all: the client's round against target, momentum, founder contact, promised vs delivered, risks; `--qbr` for a review kit |
| `engagement-radar` | Fixed-fee instalments and the phase starts that trigger them, plan ends, extension months and notice dates (and retainers, success fees and tails for practices that use them), from signed letters only; drafts the emails |
| `competitor-brief` | Battlecard against other advisors, platforms or doing it yourself, from sourced facts and the practice CRM's win/loss record; `--deal` for one prospect |
| `referrals` | Asks happy clients and investors from clients' rounds for intros, as forwardable Gmail drafts; `--log` files a referred lead with its referrer |

**Playbook and assets**

| Command | Does |
| --- | --- |
| `playbook` | Opens the playbook and every asset (kits, Snapshot and close-out templates, offer and kickoff decks, proposal, engagement letter, questionnaire, addendum); on a first run it runs `setup`, which builds them; `update` rebuilds, keeping in-place edits unless you say otherwise |
| `brand-update` | Sets your brand from your website and guidelines (accent and tints with contrast checks, ink, paper, fonts, logo, names) into `.yt-raise/brand.json` |
| `customise-playbook` | Changes the process, scripts, slides or templates by chat, as your own copies in `.yt-raise/overrides/`; `diff`, `check` after a plugin update, `reset` |
| `export-assets` | The decks as editable .pptx and the documents as .docx, as a folder or zip, and into Drive on approval |

**Desk** work — signal intake and deal backfills — moved to the Yellowtail team's `yt-admin` plugin
(Yellowtail Admin, `perryjsteward/yt-admin`) in 0.14.0.

The plugin ID is restored to `yt-raise` (previously `club`, then `raise`); existing Claude Code installs migrate through the marketplace rename map.
For a manual move, install `yt-raise@yellowtail-raise` and remove `club@yellowtail`. Existing `.yt-raise/`,
`practice.md`, CRM and assets stay in place.

Start with `setup`. This plugin installs independently; add `yt` separately for client rounds.

## Install

Add this private GitHub repository as its own marketplace (see [INSTALL.md](INSTALL.md)):

```
/plugin marketplace add perryjsteward/yt-raise
/plugin install yt-raise@yellowtail-raise
```

**Install `yt@yellowtail-club` separately when you need client rounds.** `onboard-client` hands each signed
client over to it: the client's round runs in their Yellowtail project with `/yt:meetings prep`,
`/yt:meetings summary`, `/yt:daily inbox`, `/yt:pipeline review` and the rest. Prospective clients are
not in Yellowtail, so the practice's own selling stays with this plugin's skills and the folder's CRM
(`crm/prospects.csv`): `/qualify` and `/tier-prospects` for where each stands, `/prospect-outreach`
for the next email, `/competitor-brief` for a founder's pushback.

## Playbook and assets

The Yellowtail Raise playbook and every asset it links to ship inside this plugin and are built locally by
`scripts/build_assets.py` (Python 3.9+; `python-pptx` and `python-docx` for the editable decks and
documents; Chrome, Chromium or Edge so the .pptx is the HTML deck's design. LibreOffice only for
`build_assets.py visual-check`, which compares the two). Three layers, each taking precedence over the one above:

| Layer | Where | Changed by |
| --- | --- | --- |
| Standard assets | `assets/` in this plugin | plugin releases only, never by a skill |
| Practice brand | `.yt-raise/brand.json` in the working folder | `/brand-update` |
| Practice customisations | `.yt-raise/overrides/` in the working folder | `/customise-playbook` |

**Share `.yt-raise/` with the team** (commit it, or keep it in a shared folder) so everyone builds the
same playbook in the same brand. `yt-raise-assets/` is build output: don't share or edit it, rebuild
it. The engagement letter template is a DRAFT pending lawyer review.

**The skills fill these templates for one client**, never a Google Drive template:
`build_assets.py fields <asset>` lists an asset's named placeholders and `fill <asset> --values
<file>` writes it filled, in the practice's brand and from its own copy if it has one, into
`yt-raise-assets/clients/<client>/` (markdown for documents, HTML for the Snapshot and close-out
pages, HTML and an outline for the kickoff deck; .docx and .pptx on request). Anything not filled shows as
`[to confirm: key]`. Details: `references/assets.md`.

**In claude.ai, each asset is published once, privately, and reused.** Every asset is its own
private artifact, "<practice> – <Asset>": the playbook, the three kits, the two templates, an Asset
Index, the decks (from the Slides artifact type where your account has it) and the documents (from
Docs). **`assets.csv`** in the practice folder records each one's link, so `/playbook`
opens them instead of rebuilding, publishes only what is missing, and rebuilds only when you say
"update" or after `/brand-update` or `/customise-playbook`, always to the same links. A client's
Snapshot, proposal, letter, kickoff deck, close-out report or addendum is its own artifact,
"<client> – <Asset>", recorded in that startup's `startups/<slug>/assets.csv` and refilled to the
same link when its inputs change. .pptx and .docx are
made by `/export-assets`, or when you ask for that format. Nothing is shared until you share it. In
Claude Code, or anywhere without artifacts, the files are built locally once and reused. Details:
`references/assets.md` § Output delivery.

## Connector and enrichment

Yellowtail Raise runs on **Yellowtail Admin**, the Yellowtail team's connector
(`https://www.yellowtail.club/api/mcp/admin`, platform admins only), not on Yellowtail Club
(`/api/mcp`, the customers' connector, which `yt` uses). Admin lists every Club tool plus the desk's,
so one connector covers both the practice and its clients' rounds. Sign in with a platform admin
account; anyone else is refused. In claude.ai or Claude Desktop, name the connector **Yellowtail
Admin**.

The plugin's `.mcp.json` points at
`https://www.yellowtail.club/api/mcp/admin?toolsets=catalog,tenancy,pipelines,enrichment,sales`.
The first four are what a bare URL lists. `sales` is the desk's own group and has to be named:
it holds the Proposal and Investor Snapshot records (`create_proposal`, `create_snapshot` and the
rest). Those records are platform-admin only and belong to no workspace, project or deal, so
`/create-proposal` and `/investor-snapshot` need a desk login.

The `enrichment` tools are **Hunter inside Yellowtail**, on the workspace's own Hunter key (Settings
→ Integrations): `find_email`, `verify_email` and `domain_search` find and check founders' and
partners' work emails, and `export_list` hands a list to outreach as a CSV or a Hunter Leads list
(never a campaign). Only Hunter's `valid` with a score of 90 or more is filed `verified`. Each call
spends the workspace's Hunter quota; with no key the skills carry on without it.

Connectors: `CONNECTORS.md`. Writing Google Docs: `references/drive-documents.md`. What changed:
`CHANGELOG.md`. Rules every skill keeps: `references/house-rules.md`; how results are shown: `references/display.md`.
