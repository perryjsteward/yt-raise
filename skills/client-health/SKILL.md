---
name: client-health
description: Yellowtail Raise — Health check of one active client engagement (or every one) — the client's round from their own project's pipeline (committed against target, momentum from the event log, stalled deals, and the round's timeline with overdue or moved milestones), the relationship with the founder (email and meeting recency), what the advisor promised in the proposal and on calls against what was delivered, the risks, and a QBR-style summary to take into a review with the founder. Engagements are the Won rows in the practice folder's CRM, with the signed terms from the startup's folder. Read-only apart from an optional activity line and next step on the client's CRM row and, on approval, any missing milestone on the round's timeline. Use when the advisor says "how's the Heatloop engagement going", "client health", "are we at risk with Juniper", "prep my QBR with Priya", "check all my clients", or "/client-health".
argument-hint: "[client name | --all] [--qbr] [--since 2026-07-01]"
---

# Client health

A retained client rarely leaves over one bad week; they leave because the round stalled, nobody
said so, and the things promised at signature quietly didn't happen. This skill reads an engagement
the way the founder will judge it — is my round moving, do I hear from my advisor, did they do what
they said — and says where it stands, with the evidence, before the founder has to ask.

The engagement is in **the practice folder** (`practice-folder.md`): the client's row in
`crm/prospects.csv` (`client_project` names its Yellowtail project), its log in `crm/activity.csv`,
the signed proposal or engagement letter in `startups/<slug>/`. The round is in **the client's
project in Yellowtail**: its pipeline, deals (the investors), timeline and notes.

Read `${CLAUDE_PLUGIN_ROOT}/references/house-rules.md` first, then
`${CLAUDE_PLUGIN_ROOT}/references/practice-folder.md`, then
`${CLAUDE_PLUGIN_ROOT}/references/practice-profile.md`.

## Tools

| Tool | For | Required |
| --- | --- | --- |
| `practice.md` (plain file) | The profile; the practice's workspace in `## Yellowtail` | yes |
| `crm/prospects.csv`, `crm/activity.csv` (plain files) | The engagements (stage `Won`), their `client_project`, founders, next steps; the `signed` line and the log of touches and promises | yes |
| `startups/<slug>/` (plain files) | The signed `proposal.md` or `engagement-letter.md` (services promised, fee lines), `notes.md` | yes |
| `whoami`, `get_project`, `list_project_members` | Every project the advisor can reach; the client's project; its guests (the founders) | when connected |
| `list_pipelines`, `get_pipeline` (client project) | The round: stages, `target` and `currency`, status, `openValues` | yes |
| `list_milestones` | The round's timeline: kickoff, phase starts, plan end, extension notice, the round's own dates; each with `status` | yes |
| `create_milestone`, `update_milestone` | A missing engagement date; a phase that started with no `doneOn` | on approval |
| `list_deals` (client round) | Open, then `status: "won"` and `"lost"`, every page | yes |
| Yellowtail `list_history` | Momentum: `{ projectId, entityType: "deal" }` newest first, paged to the window — `stage_changed`, `status_changed`, `contact_added` | yes |
| `list_project_notes` (client project) | Call notes and intel the advisor captured | optional |
| Gmail `search_threads`, `get_thread` | Email cadence with the founders, this period vs the last | optional |
| Calendar `search_events` | Meetings with the founders, past and booked | optional |
| Google Drive `search_files`, `read_file_content` | A signed copy kept only in Drive, if the folder has none | optional |
| `crm/prospects.csv`, `crm/activity.csv` | Health verdict and next step on the client's row | on approval |

## Steps

### 1. Find the engagements

Read `practice.md` and `crm/prospects.csv`. Active engagements are the rows at stage **Won**. Match
each to its client project: the row's `client_project` (`get_project`), which `/onboard-client`
writes; otherwise a project in the practice's workspace (the profile's `## Yellowtail` line) with
the startup's name. Ambiguous → ask, never guess. One client named → that one; `--all` → every row
won in the last 12 months (the `signed` line's date) whose round isn't closed (pipeline status) —
say which were skipped and why.

**No client project** (Yellowtail not connected, or not onboarded yet): step 2's round and
timeline are **not visible**; score what the folder, mail and calendar show (relationship,
promised vs delivered from the signed document and `crm/activity.csv`, the fees with dates as
planned), list what was skipped, and say once how to connect: an account (request access at
https://www.yellowtail.club), the Yellowtail connector (`CONNECTORS.md`), then `/setup yellowtail`
and `/onboard-client`. The dashboard needs Yellowtail; without it, the document fallback
(display.md §4).

### 2. Read the round

On the client project: the round pipeline (ask if several are raising), every deal. Then:

- **Committed vs target.** Hard (won, or comments show signed documents or money) and soft
  (a commit stage, not signed) per currency, never added across currencies or converted; the
  target is in the pipeline's `currency`. Show the arithmetic.
- **Momentum.** From Yellowtail `list_history` over the window (default 30 days) and the window
  before it: stage moves forward, deals won, passes, new contacts. "6 moves forward, 2 passes (prior
  30 days: 11, 1)". A pipeline with no events in 14 days is a headline.
- **Stalled deals.** Active or commit-phase deals with `lastActivityAt` older than 14 days, a
  `nextStepOn` in the past, or no next step (`**Next:**` comment line as fallback on old deals).
- **Lead.** Is there a lead investor in a commit phase? No lead past week 6 of outreach is a risk.
- **Timeline.** `list_milestones { pipelineId }`: any milestone `overdue` or `due_soon`, and any
  rescheduled in the window (`list_history { projectId, entityType: "pipeline" }`,
  `milestone_rescheduled`, with the note). A slipped `lead_term_sheet` or `legal_close` past
  `plan_end` is a headline. Missing `kickoff`, `plan_end` or `extension_notice` → worked out from
  the signed proposal (kickoff + 3 or 6 months; plan end − the notice), shown as "from the
  proposal", and offered as a milestone card.

### 3. Read the relationship

Founders = the project's guests (`list_project_members`), the CRM row's `founder` and the founders
in `startups/<slug>/notes.md`. With Gmail:
threads with their addresses in the window and the one before — count, who wrote last, days since
the advisor's last email; `crm/activity.csv`'s `email`, `call` and `meeting` lines and the row's
`last_contact_on` count too. Open a thread with `get_thread` before calling it unanswered; never judge
from a search preview. With a calendar: last meeting with them, next one booked. No email or calendar
connected → this dimension is **not visible**, not green.

### 4. Promised vs delivered

Promises come only from written sources: the services in the signed proposal
(`startups/<slug>/proposal.md`) or a separate engagement letter (`engagement-letter.md`), the
round's timeline (each milestone's `dueOn` is a date the advisor committed to), the client's
`crm/activity.csv` lines and `notes.md`, and `**Next:**` lines or "we will…" in the advisor's own
comments and call notes in the client's project. For each: delivered (cite where — "investor list of
60 sent, activity 12 Aug"), late (due date passed), or no record. "No record" is not "not done": ask the
advisor rather than accuse the engagement.

### 5. Read the fees

From the profile's **Pricing model** and the signed terms (as `/engagement-radar` step 2 reads them):

- **Fixed fee** — which instalments have triggered (signing, each phase start: the timeline's
  `outreach_start` and `calls_start` `doneOn`, else a dated line in `crm/activity.csv` or the round's
event log; signing is the `signed` line)
  and which are "waiting for Outreach to start"; plan end (the `plan_end` milestone); weeks to plan
  end; the extension decision date (`extension_notice`). Within 4 weeks of plan end, the
  verdict carries the extension question: is the round on track to close by plan end, or will the
  founder need extension months (at the profile's extension terms)?
- **Retainer + success** (only for a practice that uses them) — term end, notice deadline, any
  success fee the round has triggered.

Invoice status is not visible unless the advisor says; never call an instalment unpaid.

### 6. Score

| Dimension | Green | Amber | Red |
| --- | --- | --- | --- |
| Round progress | committed on pace for the target date | behind, with active deals to close the gap | behind, little active value, or no lead late |
| Momentum | as many forward moves as last period | slower | none in 14 days |
| Timeline | milestones met or on plan | one `overdue`, or one moved in the window | several overdue, or close slipping past plan end |
| Relationship | founder contact weekly, next meeting booked | 2–3 weeks since | 3+ weeks, or emails unanswered either way |
| Delivery | promises delivered or on time | one late | several late, or a headline promise missed |
| Commercial | fees per `/engagement-radar` in order: instalments invoiced as their phases start, or retainer and term in order | plan or term end within 4 weeks, an instalment due, or a phase started with no date recorded | dispute, overdue fee, or plan or term ended with no decision |

Overall verdict = the worst dimension that is driving it, in one sentence. Dimensions with no data
are **not visible** and don't count toward green.

## Output

Display: dashboard — a live Yellowtail Dashboard artifact for the project, made once and reused; cards inline (`${CLAUDE_PLUGIN_ROOT}/references/display.md` §4). Yellowtail's reads draw nothing on the way; this output is the one thing shown (§ Only the answer is drawn).

```
Heatloop — Series A · engagement since 2 Jun 2026 · health: AMBER (relationship, momentum)
Round: $1.4m hard + $0.6m soft of $5.0m target (40%) · lead: none · 22 open, 3 won, 9 passed
```

Then the dimension table with evidence and links (`/pipelines?pipeline={pipelineId}&deal={dealId}`),
a **Commercial** line (for a fixed fee: "instalment 2 of 3 triggered 8 Sep · instalment 3 waiting
for Calls to start · plan ends 4 Nov, 3.5 weeks away"),
**Watch items** (signal, why it matters, suggested action), **Promised vs delivered**, and what was
not visible. With `--all`: one row per client (verdict, driver, committed %, days since founder
contact), worst first, then each amber or red client in full.

**`--qbr`** adds the review kit: value delivered since signature (meetings won, investors in
diligence, commits — counted from the pipeline, never rounded up), what's working and what isn't,
open promises, the plan for the next 30 days, the asks of the founder, and an agenda. Offer it as a
markdown document (uploaded to Drive only if asked), and the meeting through `/yt:meetings schedule`.

## Card (optional)

```
### 1. Heatloop — log health on the engagement (practice folder)
crm/prospects.csv · row "heatloop" · Won
- next_step: "Friday report" → "Call Priya: reset the target list" · next_step_on: 2026-10-10 → 2026-10-13
crm/activity.csv · +1
- 2026-10-09, heatloop, note, "Health AMBER: no founder email in 19 days; 0 forward moves in 14 days", Jack
```

A missing engagement date, or a phase that started without a `doneOn`, adds a timeline line to the
card (`create_milestone` or `update_milestone` on the client's round). On approval: those first,
then the CRM row (written back whole, only this row changed) and the activity line
(`practice-folder.md` § Reading and writing the files); the report ends with the files changed.
Nothing else on the client's own round is changed here; deal fixes there go through
`/yt:pipeline update`.

## What comes next

- `/client-update` to send the founder this week's picture — the honest version.
- `/engagement-radar` for the commercial side (it drafts the invoice-cover and renewal emails);
  `/yt:pipeline review` on the client's round.
- `/extension` when the plan end is within 4 weeks: extend or close out.
