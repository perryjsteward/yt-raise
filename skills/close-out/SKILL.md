---
name: close-out
description: Yellowtail Raise — Close a Yellowtail Raise engagement when the round closes or the plan ends without an extension. Writes the close-out report by filling the closeout-template with build_assets.py, as the advisor's private artifact, refilled to the same link when the numbers change - engagement totals, the timeline from the round's milestones, the funnel, feedback themes from /yt:pass-analysis and the warm investors with their next steps - exports the round's pipeline as a CSV, and drafts the close-out email with the Close-out booking link (or a Calendly single-use link) and the testimonial and referral ask from /referrals. Reads the round from the client's Yellowtail project and the signed terms from the practice folder, logs it on the client's row in the folder's CRM and offers to remove the founders as guests; a project cannot be archived. Cards first, drafts only, writes on approval. Use for "close out Heatloop", "the Heatloop round closed, wrap it up", "they're not extending", "/close-out".
argument-hint: "<client name>"
---

# Close out

An engagement ends well when the founder walks away with the record of their round, the investors
still worth talking to, and a reason to recommend us. This skill writes that record, hands over the
data, and makes the asks while the goodwill is fresh.

The engagement is in **the practice folder** (`practice-folder.md`): the client's row in
`crm/prospects.csv` (`client_project` names its Yellowtail project), its log in `crm/activity.csv`,
the signed proposal or engagement letter in `startups/<slug>/`. The round (every deal, the timeline,
the lists) is in **the client's project in Yellowtail**.

Read `${CLAUDE_PLUGIN_ROOT}/references/house-rules.md` first, then
`${CLAUDE_PLUGIN_ROOT}/references/practice-folder.md`, then
`${CLAUDE_PLUGIN_ROOT}/references/practice-profile.md`, then
`${CLAUDE_PLUGIN_ROOT}/references/drive-documents.md` (filling an asset; the optional Drive upload), then
`${CLAUDE_PLUGIN_ROOT}/references/assets.md` § Output delivery.

## Tools

| Tool | For | Required |
| --- | --- | --- |
| `practice.md` (plain file) | The profile (Close-out booking link, voice, Drive folder, Pipeline stages); the practice's workspace | yes |
| `crm/prospects.csv`, `crm/activity.csv` (plain files) | The client's row (stage `Won`, `client_project`, founder); the `signed` line; the close-out record, on approval | yes |
| `startups/<slug>/` (plain files) | The signed `proposal.md` or `engagement-letter.md`: track, plan length, when the timeline lacks them | when needed |
| `whoami`, `list_pipelines`, `get_pipeline`, `list_deals`, `get_deal` | The client's round, **every** deal: open, `status: "won"` and `"lost"`, every page | when connected |
| `get_project`, `list_project_members` | The client's project and its guests | when connected |
| `list_milestones` | The round's timeline: kickoff, launch, outreach start, calls start, lead term sheet, legal close, plan end | yes |
| `update_milestone`, `create_milestone` | Mark a milestone done (`doneOn`) that happened but isn't recorded | on approval |
| Yellowtail `list_history` | The funnel: `{ projectId, entityType: "deal" }`; reschedules: `entityType: "pipeline"` | yes |
| `list_lists`, `export_list` (`{ listId, format: "csv" }`) | The investor list's people as a CSV | optional |
| `build_assets.py fields` / `fill` | The `closeout-template` filled for this client | yes |
| `startups/<slug>/assets.csv` (plain file) | An earlier Close-out Report artifact and its Inputs | yes / on approval |
| Google Drive `create_file`, `read_file_content` | Upload the report (and the CSV), if the advisor wants it in Drive | optional |
| Calendly `users-get_current_user`, `event_types-list_event_types`, `scheduling_links-create_single_use_scheduling_link` | A one-time booking link for the close-out call | optional |
| Gmail `create_draft` | The close-out email | optional — paste-ready text without it |
| `remove_project_member` | Remove the founders as guests (platform admins; others in the app) | on approval |

## Steps

### 1. The engagement

Read `practice.md` and the client's row in `crm/prospects.csv`, then the client's project (as
`/client-health` step 1: the row's `client_project`). Confirm with the advisor why it is closing:
the round closed, or the plan ended without an extension. Never infer "closed" from silence.

**No client project** (Yellowtail not connected, or never onboarded): the round can't be read, so
the report's totals, funnel, warm investors and the export are left for the advisor (`[to confirm:
key]`), the dates come from the signed document, and the guest offer is skipped. The email and the
CRM record still go ahead. Say what was skipped and, once, how to connect: an account (request
access at https://www.yellowtail.club), the Yellowtail connector (`CONNECTORS.md`), then
`/setup yellowtail`.

### 2. Read the round

Every deal on the round, all statuses, every page. From those and `list_history`:

- **Totals.** Investors contacted, meetings held, firms in diligence, term sheets, committed (hard
  and soft, per currency, never converted or added across currencies), against the target.
- **Timeline.** From the round's timeline (`list_milestones`): each milestone with its planned date
  (`dueOn`) and when it happened (`doneOn`), and any reschedule with its reason (pipeline history,
  `milestone_rescheduled`). Signature from the `signed` line in `crm/activity.csv`. A milestone that
  happened but has no `doneOn` (the event log, a deal comment or a dated activity line shows it) → an `update_milestone` line on the
  card; one missing altogether → `not recorded`, or a `create_milestone` line when the date is
  known. Plan end and extension notice that the timeline lacks → the signed proposal or letter in
  `startups/<slug>/`, labelled so.
- **Funnel.** Count per stage reached (a deal that passed at Partner meeting counts as reaching it).
- **Feedback themes.** Run **`/yt:pass-analysis`** on the round and take its themes, each with the
  number of passes behind it.
- **Warm investors.** Open deals and passes with a positive reason ("too early, come back at
  Series B"): firm, contact, what they said, and a **next step** with a date for the founder to own.

### 3. The pipeline export

- A **list** behind the round (`list_lists` on the project): `export_list` with `format: "csv"`.
  People with no email come back in `missingEmail`; say so.
- Otherwise build a **deals CSV** from `list_deals`: firm, stage, status, value, currency, primary
  contact, next step, next step date, last activity. Every deal, every status.

The CSV goes into the chat, and into the client's Drive folder only if the advisor asks.

### 4. The report

**Published before?** `startups/<slug>/assets.csv` (`assets.md` § Client copies; no file or row →
Artifact `action: "list"` for "<Client> – Close-out Report"). A report there whose **Inputs**
still match (the round's totals and status) → open it and say so; refill only when asked or the
numbers moved, and say what moved.

`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/build_assets.py" fields closeout-template` lists its fields.
Fill them from step 2: totals, timeline, funnel, feedback themes, warm investors and their next
steps. A field with no source stays `[to confirm: key]` and is listed on the card. The filled HTML
(the practice's brand) is the report; it is written on approval.

### 5. The booking link

The profile's **Close-out** booking link, quoted as written. With Calendly connected and the
advisor preferring a one-time link: `users-get_current_user`, then `event_types-list_event_types`,
the event type named like the profile's Close-out line; the single-use link is created **only after
the card is approved**, since every call makes a new one. `none yet` and no Calendly → the email
asks for times instead.

### 6. The close-out email

To the founders (the project's guests and the CRM row's founder): thanks, the headline result in one
sentence, the report link, the CSV, the warm investors to keep warm, the booking link for a
close-out call, then the **testimonial and referral ask**, written as `/referrals` writes it
(specific, easy to forward, no pressure). In the profile's voice, under 250 words.

### 7. Cards

```
### 1. Close-out — Heatloop (round closed)
Client: crm/prospects.csv row "heatloop" · Won · project "Heatloop" (Northbank Advisory)
- Report · closeout-template filled · private artifact "Heatloop – Close-out Report" (new)
  (upload to Drive: `1: drive`)
  Totals · 64 contacted · 21 meetings · 4 diligence · 1 term sheet · $2.1m committed of $2.0m
- Export · deals CSV, 64 rows (in the chat)
- Timeline · legal_close done 2026-12-12 (from the deal's comment, 12 Dec) · plan_end 2027-01-21 unchanged
- Booking · the profile's Close-out link
- Email · draft to Priya Shah · "Heatloop's round: the record, and thank you" (testimonial + referral ask)
- CRM · next_step and next_step_on cleared · stage Won (unchanged; no finished-engagement stage)
- Log · crm/activity.csv +1: 2026-12-15, heatloop, note, "Engagement closed: round closed. Report:
  <report link>", Jack

### 2. Project access — offer
Project "Heatloop" stays as it is (a project can't be archived). Remove guests: Priya Shah, Tom Ellis?
```

On approval, in order: `update_milestone` / `create_milestone` for the timeline lines; the report
with
`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/build_assets.py" fill closeout-template --values <values.json> --out yt-raise-assets/clients/<client-slug> --publish-manifest --urls yt-raise-assets/artifact-urls.json`,
checked (`drive-documents.md` §2), handed over as `assets.md` § Client copies says ("<Client> –
Close-out Report", republished to its URL when it exists, never shared automatically; its row in
`startups/<slug>/assets.csv` with its Inputs; the local file without an Artifact tool), and
uploaded to Drive only if asked (§3, read back); the Calendly
link, if one was chosen; Gmail `create_draft` with the report attached or linked (never sent); then
the CRM row (`next_step` and `next_step_on` emptied, written back whole with only this row changed)
and the activity line (`practice-folder.md` § Reading and writing the files). If the profile's
**Pipeline** line has a stage for finished engagements (e.g. "Completed"), move the row's `stage`
there too, with a `stage` activity line; otherwise it stays `Won`.

**Archiving the project.** There is no archive: `update_project` changes only `name` and
`description`, and a renamed "(archived)" project is not an archive, so never do that. The project
stays, with its round and notes, as the record. What the card offers instead is **removing the
founders as guests**: `remove_project_member({ projectId, userId })` for a platform admin; anyone
else is told to remove them in the app (project settings → members). Deleting the project
(`delete_project`) is never offered here.

## Output

Display: document — a private, Yellowtail-branded artifact; cards inline (`${CLAUDE_PLUGIN_ROOT}/references/display.md` §5). Yellowtail's reads draw nothing on the way; this output is the one thing shown (§ Only the answer is drawn).

Whether the report was reused, refilled or new (the artifact card shows its link; the file path
without an Artifact tool), the Drive link, the CSV, the draft, the milestones updated, the CRM
record, guest changes, and what wasn't recorded, then the files changed (`crm/prospects.csv: 1 row
· crm/activity.csv: +1 · startups/heatloop/assets.csv: 1 row`).

## What comes next

- `/referrals` to follow up the ask, and `--log` when an intro comes back.
- `/create-asset` for a case study, if the founder agrees to be named.
- `/close-out` again if late deals land: it refills the same Close-out Report artifact.
