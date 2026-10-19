# The practice folder

A practice's own business — its profile, its assets, the prospective clients it is courting, their
proposals, Snapshots and letters — lives **in files, in the practice folder**. Yellowtail holds only
**client projects**: one workspace for the practice, one project per signed client (Perry, 19 Oct
2026). Every skill in this plugin reads this page before it touches either.

## Where it is

The practice folder is the session's working folder: open it in Claude Code or the desktop app.
`/setup` lays it out; `practice.md` at its root (first line `# Yellowtail Raise profile`) is how a skill knows
it is in one.

- **No `practice.md` here** → say this isn't the practice folder yet and offer `/setup`, which
  creates it here. Skills that only research or draft carry on and show their result inline,
  saving nothing.
- **No working folder at all** (a claude.ai chat without one): the practice's files can't be kept
  between conversations. Say so once, suggest opening the practice folder in the desktop app or
  Claude Code, and do what needs no file (research, drafts shown inline).

## Layout

```
practice.md                 the Yellowtail Raise profile (practice-profile.md § The template)
crm/prospects.csv           the CRM: one row per startup the practice is courting or has won
crm/activity.csv            the log: one row per touch (email, call, proposal sent, signed…)
assets.csv                  the asset registry (assets.md § The asset registry)
startups/<slug>/            everything about one startup, from first look to close-out
  research.md               /research-prospect
  discovery-prep.md         /discovery-prep
  competitor-brief.md       /competitor-brief
  snapshot.md               /investor-snapshot, with investor-snapshot.html (shared as an artifact or PDF)
  proposal.docx, .md        /create-proposal (the Word document is what gets signed)
  proposal-signed.pdf       the signed copy, saved by /create-contract
  engagement-letter.docx    /create-contract, only when a client asks for a separate letter
  notes.md                  anything else worth keeping: more founders, call notes
.yt-raise/                  brand.json and overrides/ (assets.md § Three layers)
yt-raise-assets/            build output, safe to delete (client copies in clients/<slug>/)
```

A startup's **slug** is its name in lowercase with hyphens (`heatloop`, `north-sea-robotics`), made
once and never changed; it is the CRM's `id` and the folder's name.

## crm/prospects.csv

UTF-8, comma-separated, a header row, quoted where a value holds a comma, quote or line break. The
columns, in this order:

| Column | What goes in it |
| --- | --- |
| `id` | the slug |
| `startup`, `website` | name; https URL |
| `stage` | `Lead` · `Qualified` · `Proposal` · `Contract` · `Won` · `Lost`, or the stage names in the profile's **Pipeline** line |
| `fit` | `strong`, `good` or `possible`, then the score: `strong 82` |
| `source` | where it came from: `prospect`, `inbound`, `referral: Sara Lund`, `event: SLUSH` |
| `founder`, `founder_role` | the primary contact (others go in `startups/<slug>/notes.md`) |
| `founder_email`, `founder_email_status` | the address, and `verified` or `unverified` (house rules §5) |
| `founder_linkedin` | https URL |
| `round`, `raise_size` | the round they are raising, and its size as written (`€2–3M`) |
| `next_step`, `next_step_on` | what happens next, and when (`YYYY-MM-DD`) |
| `last_contact_on` | the last touch, either way |
| `owner` | the advisor who has it |
| `proposal_status`, `proposal_amount` | `draft` · `sent` · `accepted` · `declined` · `withdrawn`; the fee as quoted |
| `proposal`, `snapshot`, `engagement_letter` | a path in the folder (`startups/heatloop/proposal.md`) or an artifact URL |
| `client_project` | the Yellowtail project id, once onboarded |
| `created_on`, `updated_on` | `YYYY-MM-DD` |
| `notes` | one line; anything longer goes in `startups/<slug>/notes.md` |

## crm/activity.csv

`date, id, kind, summary, by` — `kind` is one of `email`, `call`, `meeting`, `stage`, `snapshot`,
`proposal`, `signed`, `note`. It replaces deal comments. **Append only**: never change or remove a
row, the advisor's included.

## Reading and writing the files

- **Read the whole file; write it back whole**, with only the rows you meant to change changed.
  Keep the header and the column order, every column the advisor added, and every row in the order it
  was. Never sort, dedupe or reformat on the way through.
- **Cards first** (house rules §2): a CRM change is a card showing the row before → after; a new
  prospect shows the new row. Write only on approval. The `activity.csv` line for something a card
  just did goes with that card, not on a card of its own.
- **The files are the advisor's.** They open them in a spreadsheet app and edit by hand. A file that
  doesn't parse, or has lost a column a skill needs, is reported (which line, which column) and left
  alone — never rewritten to fix it. A write that fails because the file is open elsewhere: say to
  close it and try again.
- **Practice-wide dashboards** (the engagement radar, a pipeline view across every client) are
  recorded in `assets.csv` like an asset — `type` `Dashboard` — and found again there, else by
  exact title (`<practice> – Engagement radar`) with Artifact `action: "list"`. A dashboard for one
  client's round belongs to that client's project, as `display.md` §4 says.
- **Duplicates** are checked before adding a startup: the same `website` domain, or the same name
  near enough (say which matched). One row per startup, ever; a lost one that comes back moves stage.
- Every report ends with the files it changed (`crm/prospects.csv: 2 rows · crm/activity.csv: +3`).

## Yellowtail: client projects only

- **What lives there:** the practice's workspace, and in it one project per signed client — its round
  pipeline, investors, lists, milestones, notes. `/onboard-client` creates the client's project; the
  delivery skills (`/kickoff-prep`, `/client-update`, `/client-health`, `/engagement-radar`,
  `/extension`, `/close-out`) work in it.
- **What never does:** anything about a prospect. No `account` companies, no Clients pipeline or
  deals, no proposal or Snapshot records, no Yellowtail Raise project or notes for the practice. A practice
  skill never calls `file_account`, `create_deal`, `create_proposal` or `create_snapshot`.
- **Reading is fine.** The investor catalog (`search_companies`, `list_people`, `search_signals`)
  is what a Snapshot or a fit check is built from.
- **The workspace** is in the profile's `## Yellowtail` section: `Workspace: <name> (<id>)`, or
  `not connected`. `/setup` asks for it (`/setup yellowtail` changes it); a skill that needs a client
  project reads it, and `whoami` confirms the user still reaches it.
- **Not connected is never a blocker.** A skill that only uses the folder carries on and doesn't
  mention it. A skill that needs a client project does everything the folder allows, lists what it
  skipped, and says once how to connect: an account (request access at
  https://www.yellowtail.club), the Yellowtail connector (`CONNECTORS.md`), then `/setup yellowtail`.
  It never stops the whole run for it.

## Proposals, Snapshots and engagement letters

They are **documents in the startup's folder**, not Yellowtail records (Perry, 19 Oct 2026):

- **Proposal — a Word document** (Perry, 19 Oct 2026). Filled from the Proposal Template
  (`assets.md` § Filling a template) into `startups/<slug>/proposal.docx` in the practice's brand,
  with `proposal.md` beside it to read and diff. Its status and fee are the CRM row's
  `proposal_status` and `proposal_amount`; sending and the founder's answer are activity lines.
- **Signing it.** With Google Drive connected, the .docx is uploaded on approval to the profile's
  **Documents in Drive** folder (`create_file` with `parentId`, converted to a Google Doc), and the
  advisor sends it for signature from Google Docs' own eSignature (Tools → eSignature → request
  signatures). The connector can't start that, so the skill gives those steps, never claims it sent
  it. Without Drive: the profile's e-sign tool, or the .docx or a PDF by email for the founder to
  sign and return. Either way the signed PDF is saved beside it (`proposal-signed.pdf`), a `signed`
  activity line is written, and `stage` moves to `Contract`, then `Won` at onboarding.
- **Engagement letter** — only when a client asks for one beside the proposal:
  `startups/<slug>/engagement-letter.docx`, signed the same way (`engagement-letter-signed.pdf`).
  There is no signing link in Yellowtail any more.
- **Investor Snapshot** — `startups/<slug>/snapshot.md` and `investor-snapshot.html`, built from the investor catalog,
  shared as a private artifact or a PDF. Nothing tracks who opened it; a reply is an activity line.
