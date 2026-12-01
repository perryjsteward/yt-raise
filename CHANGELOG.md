# Changelog

## 0.16.0 (1 Dec 2026)

- **Portfolios and co-investors** (the app's 1 Dec 2026 plan). Yellowtail now records funding rounds,
  so every investor firm has a Portfolio and Co-investors. Four new read tools in
  `tests/mcp-tools.json`: `list_portfolio`, `list_co_investors`, `list_funding_rounds`,
  `get_funding_round`. This plugin only reads them; rounds are the desk's to file.
- `/investor-snapshot` reads each catalog candidate's portfolio as fit evidence (what it has backed,
  how recently, whether it led; an empty one is not filled yet, never "no deals"), and maps the
  syndicate with `list_co_investors` around the likely lead and the founder's backers: co-investors
  become candidates scored like any other, and the warm paths and warm-intro sources cite the shared
  companies and the last date together. `upgrade_required` is said once and the Snapshot goes on.
- `/kickoff-prep`: the deck's list approach draws its warm paths and syndicate from the same reads.

## 0.15.4 (29 Nov 2026)

- House rules synced with `yt-admin` 0.7.0, and the shared `references/contact-research.md`
  added: the contact pass is a gate on filing any new firm or person (§5). This plugin files through
  `/yt:investors research`, so nothing else changes here.

## 0.15.3 (15 Nov 2026)

- House rules synced with `yt-admin` 0.6.0: §2's fifth exception is an order's review sheet: the
  desk's order runs research into a spreadsheet a person approves, and only approved rows are filed.
  Nothing else changes for this plugin.

## 0.15.2 (15 Nov 2026)

- House rules synced with `yt-admin` 0.5.0: §2 names the desk's unattended order run
  (`/yt-admin:fulfil-orders --deliver`) as the fifth thing that files without a card, and says
  exactly what it may file. Nothing else changes for this plugin.

## 0.15.1 (15 Nov 2026)

- House rules synced with `yt` 0.12.1: §12 says customers on Yellowtail Club never create tags
  (they ask the team), and the Raise team creates approved ones on Yellowtail Admin as the new
  `references/new-tags.md` says.

## 0.15.0 (5 Nov 2026)

- **`yt`'s commands are nine areas with actions** (`yt` 0.12.0): every `/yt:` command named here
  is the new one (`/yt:investors find`, `/yt:pipeline add`, `/yt:meetings summary`, …). The
  marker `Auto-filed by /find-investors, unreviewed` is unchanged.
- House rules and display guidance synced with `yt` 0.12.0 (byte-identical across the three
  plugins); house rules §2 names `/yt-admin:signals scan`.

## 0.14.1 (4 Nov 2026)

- `tests/mcp-tools.json` is the Yellowtail Admin connector's whole list again (the customers' tools
  and the desk's), refreshed from the app's registries, with the desk's new research and Lemlist
  tools; no skill changed.
- House rules §2 (shared) names the desk's scheduled research as the fourth exception to cards.

## 0.14.0 (4 Nov 2026)

- **The desk moved to `yt-admin`** (Yellowtail Admin, `perryjsteward/yt-admin`): `/signal-intake` and `/backfill-deal-signals` are gone from here; install `yt-admin@yellowtail-admin` for them. This plugin stays on the Yellowtail Admin connector (`/api/mcp/admin`), which now answers platform admins only.

## 0.13.2 (19 Oct 2026)

- Lives in its own private `perryjsteward/yt-raise` repository, with the `yellowtail-raise` marketplace at the root. Plugin source, validation and releases are independent of the app repository. Command names and existing practice files are preserved.

## 0.13.1 (19 Oct 2026)

- The plugin ID is back to `yt-raise`, displayed as Yellowtail Raise. Commands use `/yt-raise:`, installation uses `yt-raise@yellowtail`, and the marketplace migrates `club` and `raise` to it. Service branding, independent installation and existing practice folders are preserved.

## 0.13.0 (19 Oct 2026)

- **Yellowtail Raise** (`raise@yellowtail`) replaces `club`. This is the managed fundraising service built on Yellowtail Club: prospecting, pitching, winning and serving clients. Commands use `/raise:`, and the SOP, playbook, kits, decks, documents and generated artifact titles carry Yellowtail Raise branding. The marketplace migrates `club` and older `yt-raise` installs; `.yt-raise/` and `yt-raise-assets/` keep their storage paths. `yt` remains a separate install for core Yellowtail MCP work.

## 0.12.1 (19 Oct 2026)

- Install independently from the private `yellowtail` marketplace: installing `club` no longer
  installs `yt`. Add `yt@yellowtail` separately when you want to run signed clients' rounds.
- `/help` checks which plugins are installed before recommending their commands.

## 0.12.0 (19 Oct 2026)

- **The practice runs from its folder; Yellowtail holds only clients.** The profile is `practice.md`,
  the CRM of prospective clients is `crm/prospects.csv` with `crm/activity.csv` as its log, the asset
  registry is `assets.csv`, and each startup's research, Snapshot, proposal and engagement letter live
  in `startups/<slug>/` — plain files to open and edit (`references/practice-folder.md`). No skill
  files a prospect as an account, makes a Clients deal, or writes practice notes in Yellowtail.
- **The proposal is a Word document.** `/create-proposal` fills the plugin's Proposal Template into
  `startups/<slug>/proposal.docx` in your brand; its status is the CRM row's. To sign, it goes to
  your Drive folder as a Google Doc and you request signatures with Google Docs' eSignature (or your
  e-sign tool, or by email); the signed PDF is saved beside it. Snapshots are documents too. There is
  no Yellowtail signing link or Snapshot tracking any more.
- **`/setup` lays out the folder**, builds the playbook and assets, connects the Yellowtail workspace
  where each signed client gets a project (optional, `/setup yellowtail` later), then the profile; it
  offers once to copy an older practice out of Yellowtail. **Nothing stops for a missing connector.**
- **No more 404s in the playbook.** `/playbook` and `/setup` now finish only when every asset is a
  published artifact **of yours** (a teammate's private artifacts open as 404s for you, so you get
  your own copies; `assets.csv` has a `by` column), decks are Slides and documents are Docs where
  your account has them (never plain HTML for those), and the new `build_assets.py check-links`
  passes: no link left pointing at a local file, none at an artifact that isn't yours. Anything
  missing is published and the links repointed before the playbook opens.
- The playbook, sales kit and proposal template describe the new process (CRM rows, a Word proposal
  signed by e-signature), not the Clients pipeline and the Yellowtail signing link.
- `/onboard-client` makes the client's project in the practice's workspace; the delivery skills read
  the engagement's terms from the folder and work in the client's project.

## 0.11.0 (19 Oct 2026)

- **`/setup` builds the playbook, not a project.** It no longer creates a YT Raise project or a
  Clients pipeline (they are made in Yellowtail; setup finds and reads them). Part one builds the
  playbook and every asset it needs as private artifacts in the practice's brand, opens them and
  says how to edit each; part two, optional, is the profile interview (`/setup profile` later).
- **`/playbook` sets up on a first run**: nothing published yet → it runs `/setup`; otherwise it
  opens the artifacts.
- **Edits in place are kept.** Decks and documents are edited in the artifact, and a rebuild
  (`/playbook update`, `/brand-update`, a plugin update) asks before overwriting one edited since it
  was published: keep it, save the edits as the practice's copy, or replace it. The registry's
  **Built** is now a time, to tell them apart (`assets.md` § Editing the assets).

## 0.10.3 (17 Oct 2026)

- **Only the answer is drawn**, as in `yt` 0.7.3: reads never draw, so only a skill's output is
  shown; `display: false` is gone.

## 0.10.2 (17 Oct 2026)

- **Only the answer is drawn**, as in `yt` 0.7.2: every skill passes `display: false` on its
  Yellowtail reads, so only its output is shown.
- `display.md` §2 matches `yt` 0.7.2: every Yellowtail read, including proposals, snapshots and
  their engagement, draws its own card; never repeat its rows as a table.

## 0.10.1 (17 Oct 2026)

- House rules §2 match `yt` 0.7.1: `/yt:find-investors` files the new investor firms it keeps
  without a card (firm only, marked unreviewed), the one write that skips a card.

## 0.10.0 (17 Oct 2026)

- **This plugin is now `club`, shown as Club Raise** (it was `yt-raise`, shown as YT Raise). `yt` is Yellowtail's own tools; `club` is the
  Yellowtail Club team's plugin for YT Raise, so the two no longer read alike. Commands are
  `/club:playbook`, `/club:create-proposal` and so on. **To move over:** `claude plugin uninstall
  yt-raise@yellowtail`, then `claude plugin install club@yellowtail` (in claude.ai, remove YT Raise
  and upload the new zip). Your practice's `.yt-raise/` folder, `yt-raise-assets/` build output and
  "YT Raise assets" note keep their names and keep working.
- **Results look like Yellowtail, and most stay in the chat.** Prospecting, qualifying, setup,
  onboarding and the desk's intake answer with one branded widget in the conversation, cards and
  buttons included. `/client-health` and `/engagement-radar` are **live dashboards** on Yellowtail,
  made once and reused. The playbook, decks, proposals, contracts, snapshots and the prospect
  briefs (`/discovery-prep`, `/research-prospect`, `/competitor-brief`) are branded documents, as
  the assets already were. One reference for all of it: `references/display.md`; house rules §13.
- **Yellowtail draws its own cards.** In claude.ai (and any client with MCP Apps) searching firms,
  listing investors or prospects, opening a firm, listing people, deals or signals comes back as a
  Yellowtail card from the server itself, the same whether you asked in your own words or ran a
  command. Shortlists (`/find-investors`, `/investor-prospecting`, `/club:prospect`,
  `/club:tier-prospects`) go through the new `show_shortlist` card: grouped by fit, numbered,
  with evidence and sources, ticks, and buttons that send `create 1 3` for you.
- **`/help [question]`.** Ask in your own words ("a founder asked about fees", "they signed, now
  what", "the plan ends next month", "change the proposal wording") and get the one command that
  fits across both plugins, written out for that prospect or client, with what it needs first (it
  checks the YT Raise project, Clients pipeline, profile, the prospect's stage and desk access where
  that matters) and what comes after. Covers the yt skills that work on Clients, hands round work to
  `/yt:help`, and has a troubleshooting table for the profile, brand, overrides, asset links and the
  `sales` toolset. Read-only; it runs the command only when you say so.

## 0.9.1 (16 Oct 2026)

- **Strict tagging, as in yt 0.6.4.** House rules §12 gains the gate a new tag must pass (a market
  term, used by other firms, led with by the thesis, one level under a group, one per card), and
  `/signal-intake`'s research reference maps every applicable tag kind to the most specific existing
  tag plus its parent, listing any kind left empty as **Tags not stated**. `file_investor` and
  `file_account` dry runs return `tagGaps` and refuse a new firm with no tags.

## 0.9.0 (16 Oct 2026)

- **The .pptx decks are the HTML decks' design, not a text copy.** A headless Chrome lays out each
  branded slide and the deck is drawn from that layout with native, editable shapes: columns, cards,
  timelines, tables, rules, shadows, type scale and spacing, with the speaker notes unchanged. The
  slide HTML stays the one definition, so `/brand-update` and `/customise-playbook` reach the .pptx too.
  `--pptx-mode image` gives exact, uneditable slides. Without a browser the build falls back to the
  old text-only layout and says so. The deck theme carries the brand's colours and fonts.
- **Fonts fall back safely.** Each font in `brand.json` has a `fallback` (Arial, Georgia, Courier
  New). `--pptx-fonts fallback` writes those into the .pptx, and the .docx font table names them, so
  Word substitutes them where the brand font is missing. `build_assets.py fonts [--install]`
  downloads the brand's fonts.
- **The .docx are written on a branded template** made from `brand.json`: A4, brand fonts and ink,
  an accent rule under the title, house-style tables, a running head with the practice's mark and
  website, and page X of Y.
- **`build_assets.py visual-check`** compares every built deck with its .pptx (fails above 8% of a slide
  differing, or on text off the slide, out of its card or over other text, or on a substitute font)
  and every .docx with its markdown, client copies included. It runs in CI on every plugin change.
  `fill` reports `pptx_mode` and `layout_issues`.
- **`/create-proposal` asks first and saves at once.** After `whoami` and the profile it asks every
  missing input (track, raise size and instrument, kickoff, the contact's name and work email, the
  founder's goals) in one AskUserQuestion call, and re-asks in one line for a typed value left
  empty. It then saves the proposal straight away as a `draft` record (the request is the approval)
  and reports the card afterwards: id, public link, fees, `[to confirm]` list. Later answers update
  the same record with `update_proposal`; it never makes a second one. Only `sent`, `declined` and
  `withdrawn` take a card, and sending the link is always its own Gmail draft.
- The report says plainly when no public link came back, and when there is no Investor Snapshot,
  flagging that section 2's Snapshot sentence reads oddly until `/investor-snapshot` is run.
- **Each asset is its own private artifact, made once and reused.** In claude.ai the playbook, the
  three kits, the Snapshot and close-out templates and a new Asset Index are HTML artifacts; the
  offer and kickoff decks come from the Slides artifact type and the four documents from Docs where
  the account has them (editable, exporting to .pptx, .docx and PDF), else HTML. Titles are
  "<practice> – <Asset>" (the practice name from `.yt-raise/brand.json`, else "YT Raise"), and links
  between assets point at each other's artifacts, never at local files.
- **The "YT Raise assets" note** on the YT Raise project records each artifact's link, type, build
  date and whether it uses a practice override. Every skill reads it before building; without it,
  the person's artifacts are matched by exact title. It replaces `.yt-raise/artifacts.local.json`.
- **`/playbook` reuses by default**: with everything published it opens the playbook and lists the
  rest, no build; it publishes only what is missing, and rebuilds only on "update" / `--update
  [--only <asset>]`, after `/brand-update` or `/customise-playbook` (both now end by republishing what
  they changed), or when offered after a plugin update changed a customised asset. A rebuild always
  republishes to the same links.
- **Client copies are reused too.** A client's kickoff deck, engagement letter, addendum, close-out
  report, proposal or Snapshot is "<Client> – <Asset>", recorded in the client project's "Client
  assets" note (the engagement letter on the Clients deal before there is a project; the Proposal
  and Snapshot desk records by exact title), and refilled to the same link only when asked or the
  inputs changed. The Proposal's and Snapshot's Yellowtail link stays the founder's.
- **.pptx and .docx only on request**: `/export-assets` makes them, exporting from a Slides or Docs
  artifact where one exists rather than rebuilding.
- `build_assets.py`: `build --publish-manifest` writes one manifest entry per asset (title, type,
  page, source, override, links) and takes `--urls` to point links at the registry's artifacts;
  `fill` does the same for one client. `--open` is gone: nothing opens a local browser. Without an
  Artifact tool, an existing `yt-raise-assets/` is reused unless an update is asked for.

## 0.8.0 (16 Oct 2026)

- **In claude.ai, what a skill builds is published as a private artifact, without asking.**
  `/playbook` publishes the whole pack (playbook, kits, templates, both HTML decks, the documents as
  markdown) as one artifact with its links intact, and a rebuild updates that artifact rather than
  making another. The .pptx and .docx come as files. Before, it wrote local files and only offered
  to publish.
- **Client deliverables are their own private artifacts**, named for the client ("Heatloop —
  Investor Snapshot"): `/investor-snapshot`, `/create-proposal`, `/kickoff-prep`, `/close-out`,
  `/extension` (the addendum), and `/create-asset` and `/export-assets` likewise. Never merged into the
  pack, never shared automatically. The Snapshot's and the Proposal's Yellowtail link is still what the
  founder gets; the artifact is the advisor's copy.
- `build_assets.py build` and `fill` take `--publish-manifest`: a JSON with the page, its supporting
  files, a title and the artifact's URL from an earlier publish (kept per person in
  `.yt-raise/artifacts.local.json`). `build` stages a web-only copy of the pack in
  `yt-raise-assets/_artifact/`, where links to a .docx open its markdown and links to a .pptx open
  the HTML deck.
- **Without an Artifact tool** (Claude Code, a terminal, another host) nothing changes: local files,
  opened in the browser. The rule is `references/assets.md` § Output delivery.

## 0.7.1 (16 Oct 2026)

- **The plugin loads again.** The descriptions of `/client-update`, `/create-contract`, `/engagement-radar` and `/onboard-client` were over the 1024-character
  limit, which stopped the whole plugin loading. They are shortened; the skills themselves are unchanged.

## 0.7.0 (15 Oct 2026)

From Jack's end-to-end test (`docs/plans/2026-10-15-yt-raise-test-feedback.md`).

**Added**

- **`/discovery-prep`**: the discovery-call brief (from `/research-prospect`) plus the Sales kit's
  discovery guide filled in for this founder, with the booking link and the Snapshot offer.
- **`/client-update` moved here from `yt`**: the advisor's Friday report to the client founder. A
  founder running their own raise with `yt` never needed it; `/yt:weekly-wrap` stays in `yt`.
- **Skills fill the plugin's own templates.** `build_assets.py fields <asset>` lists an asset's
  named placeholders and `fill <asset> --values <file>` writes it filled for one client, in the
  practice's brand and from its own copy if it has one, into `yt-raise-assets/clients/<client>/`
  (markdown and .docx, HTML, or the kickoff deck as HTML, outline and .pptx). Anything not filled
  shows as `[to confirm: key]`. The proposal, engagement letter, extension addendum, onboarding
  questionnaire, kickoff deck, close-out report and Investor Snapshot templates now carry
  `{{key}}` placeholders with a described sidecar; the unfilled playbook build still reads
  `[Company]`. No skill copies a Google Drive template any more.
- The onboarding questionnaire has a **Your voice** section: two or three emails the founder wrote,
  words that don't sound like them, and who approves outreach.

**Changed**

- **`/draft-outreach` is now `/prospect-outreach`**: the advisor writing to a founder to win them as a
  client, with the free Investor Snapshot offered in a post-event follow-up. `/yt:draft-outreach`
  (writing to investors) is unchanged.
- **Signing the proposal is the engagement.** The founder signs it on its Yellowtail link, together
  with Yellowtail's terms of business. `/create-contract` checks that signature first and makes a
  separate engagement letter (DRAFT, pending lawyer review) only when a client wants one, filled from
  the plugin's template as a .docx.
- **`/setup`** asks one question at a time, uses the workspace you have when there is one, drops the
  Drive template questions, and asks for the four booking links (Discovery, Snapshot walkthrough,
  Kickoff, Close-out: Calendly or Google appointment pages) and the outreach and enrichment tool.
- **`/onboard-client`** drafts the welcome email with the onboarding questionnaire attached (filled
  as a .docx, or shared from Drive) and the founder-voice ask. Yellowtail itself emails the founder's
  invite.
- **The round timeline.** `/onboard-client`, `/kickoff-prep`, `/engagement-radar`, `/extension`,
  `/close-out`, `/client-health` and `/client-update` read the round's dates from its Timeline
  milestones in Yellowtail (kickoff, launch, outreach start, calls start, lead term sheet, lead
  committed, legal close, plan end, extension notice) instead of working them out or asking again.
- Skills name shared files from the plugin root (`${CLAUDE_PLUGIN_ROOT}/references/…`), so they
  resolve wherever the skill runs.
- **Kits and playbook**: the welcome email lists "four things" (it said three), says the
  questionnaire is attached and asks for the founder's own emails; dead command names are replaced
  with real ones (`/discovery-prep`, `/prospect-outreach`, `/client-update`, `/extension`,
  `/close-out`, `/investor-snapshot`); `/investor-snapshot` no longer claims to create a project;
  the signing steps describe the signed proposal, with no DocuSeal set-up; Drive template and folder
  pointers are gone; round dates are quoted from the Timeline. `CONNECTORS.md`: Drive is optional,
  for uploads and reading a client's documents.

## 0.6.0 (15 Oct 2026)

**Added**

- **The playbook and its assets ship in the plugin**, built locally in the practice's brand instead of
  living as separate hosted pages. `assets/` holds the standard versions: the playbook (v0.8, with a
  Toolkit section), the sales, delivery and reporting kits, the Investor Snapshot and close-out
  templates, the offer and kickoff decks (one HTML file per slide), and the proposal, engagement
  letter (DRAFT, lawyer review pending), onboarding questionnaire and extension addendum.
- `scripts/build_assets.py` builds them into `yt-raise-assets/`: HTML pages, presentable HTML decks,
  editable .pptx decks and .docx documents. It also derives a brand from an accent colour with
  contrast checks, and manages the practice's own copies of assets.
- `/playbook` builds and opens everything.
- `/brand-update` sets the practice's brand from its website and guidelines (`.yt-raise/brand.json`).
- `/customise-playbook` changes content as the practice's own copies (`.yt-raise/overrides/`) that
  survive plugin updates, with `diff`, `check` and `reset`.
- `/export-assets` hands over the editable decks and documents, zipped or into Drive.
- `references/assets.md`: how the standard assets, the brand and the customisations fit together.

## 0.5.2 (10 Oct 2026)

**Changed**

- `/create-proposal` sets the Raise `plan` (`raise_now` or `raise_ready`) and hands back the
  proposal's `publicUrl`, where the founder reads it with Yellowtail's terms of business and signs it.
  Signing accepts the proposal; the skill no longer marks a signable proposal accepted by hand.

## 0.5.1 (10 Oct 2026)

**Changed**

- **Proposals and Investor Snapshots are desk records** (Perry, 10 Oct 2026). They are saved in
  Yellowtail as platform-admin records on the admin server's new `sales` toolset (`create_proposal`,
  `create_snapshot`, and the `list_`, `get_`, `update_` and `delete_` tools). They belong to no
  workspace, project or deal; the prospect is named on the record.
- `/investor-snapshot` no longer creates a project, files an account, opens or moves a Clients deal,
  or writes a project note. It searches the global catalog directly by the startup's tags instead of
  running `/yt:find-investors`, which needs a project.
- `/create-proposal` no longer reads, moves or comments on the Clients deal. It saves the proposal
  with its body, amount and doc link.
- `/onboard-client` reads the accepted Proposal and the Snapshot with `list_proposals` and
  `list_snapshots`. It marks the Proposal `accepted` alongside the won deal. There is no Snapshot
  project to reuse any more; it still reuses a project already made for the startup.
- `/create-contract`, `/kickoff-prep`, `/client-health` and `/engagement-radar` find the accepted
  Proposal with `list_proposals` and `get_proposal`.
- The connector URL names `?toolsets=catalog,tenancy,pipelines,enrichment,sales`.

## 0.5.0 (10 Oct 2026)

**New commands**

- `/investor-snapshot`: the Investor Snapshot from a website and an optional deck. Sets up (or
  reuses) the startup's project without inviting anyone, finds exactly 20 investors
  (`/yt:find-investors --snapshot`, existing backers excluded and listed as warm-intro sources),
  the partner and warm path at the top five (`/yt:find-contacts`), the deck's three biggest issues
  (`/yt:pitch-review`), and writes it as a Google Doc. Offers `/yt:create-investor` for new firms
  and opens or moves the Clients deal to Qualified.
- `/kickoff-prep`: the kickoff pack as a Google Doc (90-minute agenda with questions, the dated
  timeline for the track, questionnaire gaps, a first read of the deck, kickoff-deck slide text);
  `--recap` drafts the recap email from `/yt:call-summary`.
- `/extension`: when a plan is ending, the Friday-report heads-up, the decision email and the month
  plan; the Extension addendum, with the verbatim check, if price or scope changes.
- `/close-out`: the close-out report, the pipeline as CSV, and the close-out email with a booking
  link (a Calendly single-use link when connected) and the testimonial and referral ask. A project
  cannot be archived over MCP (`update_project` changes only name and description), so it stays as
  the record and the card offers to remove the founders as guests instead.
- `/backfill-deal-signals` (desk, platform admins only): up to ten investor firms per batch, their
  deals announced in the last 90 days as one sourced signal card each (the announcement channel as
  the type, the real date, at least one tag), duplicates skipped, dry-run, filed on approval.

**Changed**

- `/onboard-client` reuses the project made for the Snapshot (by website domain, then name) without
  asking, sets up the round with the fundraising stage set by default, and offers to put the
  Snapshot's 20 investors on it as deals at the first stage.
- **Fixed-fee pricing.** The YT Raise profile has a **Pricing model** line, with fixed fee,
  instalments (each triggered by signing, a phase start or a date) and the extension; retainer and
  success-fee lines stay for practices that use them, and `none` means a line is never quoted.
  `/setup` also records the e-sign tool and Calendly booking links.
- `/create-proposal` and `/create-contract` write a **new Google Doc** from the template's HTML
  (`references/drive-documents.md`, since the Drive connector cannot edit a Doc's body) and read it
  back to check every figure. `/create-contract` proves word for word that only the blanks changed
  (the verbatim check), fills a template marked DRAFT only as a `test` run, and offers an e-sign
  request when an e-sign connector (such as DocuSeal) is connected.
- `/engagement-radar` tracks fixed-fee instalments and the phase starts that trigger them, plan
  ends, extension months and their notice dates.
- **Tags created on approve.** Every card that files a firm lists **New tags (created on approve)**;
  on approval `create_tag` runs first (customers may create industry and focus tags) and an existing
  near-identical tag is used instead and reported.
- **Wider industry taxonomy**: 22 groups beyond climate (AI & data, Software, Fintech, Health, and
  more, with Agtech under Food & agriculture). Skills read the tree with `list_tags`, never
  hard-coded ids.
- **Hunter enrichment** in Yellowtail (`find_email`, `verify_email`, `domain_search`,
  `export_list`) on the workspace's own key, used in every contact search.
- The connector URL is now bare (`https://www.yellowtail.club/api/mcp/admin`), which lists the
  catalog, tenancy, pipelines and enrichment tools.

## 0.4.0 (9 Oct 2026)

- Missing tags proposed on cards and, on approval, created by platform admins; every person filed gets
  LinkedIn, email, X, phone and location searched, with sources; evidenced email patterns allowed as
  unverified; Hunter, Apollo and Clay named as enrichment. (The 10 Oct test run used 0.3.1.)
