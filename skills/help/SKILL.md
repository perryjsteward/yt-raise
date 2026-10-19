---
name: help
description: Yellowtail Raise — Say what to do next in running Yellowtail Raise. Takes a question in the user's own words ("a founder asked about fees", "how do I send the Snapshot", "they signed, now what", "the plan ends next month", "change the proposal wording") and answers with the one command that fits best, filled in, why, what it needs first and what it will and won't do, then the next step or the sequence when the job takes several, across both plugins (this one sells and delivers the service from the practice folder, yt runs each client's round in Yellowtail). Reads every skill in the session, the plugin's guides, the practice's profile and CRM files, and checks the setup (practice folder, profile, Yellowtail workspace, desk access) where that changes the answer. With no question, a menu and a recommended next step. Read-only; runs nothing until the user says so. Use when someone says "help", "what can you do", "how do I…", "which command…", "where do I start", "what next for this client", or "I'm stuck".
argument-hint: "[your question, in your own words]"
---

# Help

The front desk for Yellowtail Raise. Someone describes where they are with a prospect, a client or the
playbook, or what went wrong, and gets the best command for it, written out ready to run, with
the reason, what it needs and what comes after. It never does the work itself: it points, and runs
a command only when the user then says "go" (or names it).

Read `${CLAUDE_PLUGIN_ROOT}/references/house-rules.md` first.

## Where the answers come from

Never answer from memory of an older version. In this order:

1. **The skills in this session.** Every Yellowtail skill Claude can see is listed with its
   description, from this plugin and from `yt` if it is installed separately. If a task needs an
   unavailable `/yt:…` command, explain that it needs `yt` and give
   `/plugin install yt@yellowtail-club`; do not try to run the missing command. That
   list is the truth about what exists: a command not in it does not exist here, whatever this
   file says. Where the files can be read (Claude Code), open the candidates'
   `${CLAUDE_PLUGIN_ROOT}/skills/[name]/SKILL.md` before recommending one, for its inputs,
   prerequisites and what it writes.
2. **This plugin's guides**: `${CLAUDE_PLUGIN_ROOT}/README.md` (the commands, the playbook's
   layers), `${CLAUDE_PLUGIN_ROOT}/references/practice-folder.md` (the folder, the CRM files, what
   Yellowtail is for), `${CLAUDE_PLUGIN_ROOT}/CONNECTORS.md`,
   `${CLAUDE_PLUGIN_ROOT}/references/practice-profile.md` (what the Yellowtail Raise profile holds),
   `${CLAUDE_PLUGIN_ROOT}/references/assets.md` (the playbook and templates, how they are filled
   and where each published copy is recorded), `${CLAUDE_PLUGIN_ROOT}/references/prospecting-signals.md`
   (what makes a startup likely to raise soon) and `${CLAUDE_PLUGIN_ROOT}/references/drive-documents.md`.
   For "how does the service run" questions (phases, tracks, what happens in week N), the
   playbook itself is the answer: `/playbook` opens it.
3. **The Yellowtail Raise profile**, `practice.md` in the practice folder: fees, tracks, ICP and booking
   links come from there and nowhere else. Never quote a fee this file or memory suggests.
4. **The product.** `about_yellowtail`, and `/yt:help` for anything that is about running a
   client's round rather than the practice.
5. **The setup**, read only when it changes the answer (step 2).

## Tools

| Tool | For | Required? |
| --- | --- | --- |
| The practice folder (read only) | `practice.md` (set up? the profile), `crm/prospects.csv` (where a named startup stands: stage, proposal status, client project), `startups/<slug>/` (a Snapshot, proposal or letter already made) | no: without it the answer starts with `/setup` |
| `whoami` | Yellowtail signed in; `isPlatformAdmin` (the desk commands need it); the practice's workspace and its client projects | no: not connected only matters for client work |
| `list_pipelines`, `list_milestones` | A client's round and timeline, when the question is about one | no |
| `about_yellowtail` | Product questions | no |

Read-only. Never call a write tool, never spend Hunter quota, never fill or publish an asset to
find something out.

## Steps

1. **Understand the question.** Restate it to yourself as a job and place it on the client
   journey: **find** (who to approach) → **win** (qualify, discovery, Snapshot, proposal,
   contract) → **deliver** (onboard, kickoff, the round, the Friday report) → **renew or close**
   (extension, close-out, referrals) — or the **practice** itself (profile, brand, playbook,
   assets) or the **desk**. Names in the question (a startup, a founder, a client) are carried into
   the suggested command. Only when the question could mean two quite different jobs, ask one
   short question with the two readings as options; otherwise pick the likelier reading and say
   which you took.
2. **Check where they stand**, only as far as the answer needs. No `practice.md` here → `/setup` is
   step one. A profile with empty lines → `/setup profile` is step one of any answer that reads them
   (prospecting, outreach, qualifying, proposals, Snapshots). A question about one startup → read its
   row in `crm/prospects.csv` before advising: "they signed" on a row still at Proposal means
   `/create-contract` saves the signed copy before `/onboard-client`. Client work with Yellowtail not
   connected → the answer still stands, plus "connect Yellowtail for the client's project"
   (`CONNECTORS.md`, then `/setup yellowtail`). A desk command for someone who is not a platform
   admin → say it needs a desk login, and stop there.
3. **Pick the commands.** Match the job against every skill in the session, using the map below
   for the usual routes and the skills' own descriptions for everything else. Running a client's
   own round is `yt`: hand over to `/yt:help` for anything deeper than naming the command.
4. **Answer** in the format below. If nothing fits, say so plainly: the nearest command and what
   it does not cover, or that Yellowtail Raise does not do it today. Never invent a command, a flag, a fee
   or a feature.

## The usual routes

Short names here; write them in full (`/yt-raise:prospect`, `/yt:follow-ups`) in the answer.

| The user wants to… | Best | Then | Needs first |
| --- | --- | --- | --- |
| Get the practice set up (the folder, the playbook and assets, then the profile), connect Yellowtail, or change the ICP, fees or links | `/setup` (`/setup profile`, `/setup yellowtail`) | `/brand-update`, `/playbook` | a folder to work in |
| Find founders about to raise | `/prospect` | `/prospect-outreach` | the profile |
| Look properly at one startup | `/research-prospect` | `/qualify` or `/prospect-outreach` | |
| Decide what to do with inbound leads | `/qualify` | `/discovery-prep` | the profile |
| Re-rank the whole book | `/tier-prospects` | `/prospect-outreach` | the profile |
| Write to a founder we want as a client | `/prospect-outreach` | `/yt:schedule-meeting` | Gmail for drafts |
| Get ready for a discovery call | `/discovery-prep` | `/investor-snapshot` | the startup's CRM row helps |
| Send the free Investor Snapshot | `/investor-snapshot` | `/create-proposal` | Yellowtail for the investor catalog |
| Answer "why you and not X" | `/competitor-brief` (`/yt:handle-objection` for one reply) | | |
| A one-pager, case study or tailored deck | `/create-asset` | | the profile |
| Write and send the proposal (from the Proposal Template) | `/create-proposal` | `/create-contract` once accepted | the profile's fees |
| Get it signed, or a separate engagement letter | `/create-contract` | `/onboard-client` | a proposal |
| They signed: set the client up | `/onboard-client` | `/kickoff-prep` | a signed proposal or letter; Yellowtail for the client's project |
| Prepare the kickoff, or the recap after it | `/kickoff-prep` (`--recap` after) | the client's round on `yt` | an onboarded client |
| Run the client's round day to day | `/yt:daily-briefing`, `/yt:find-investors`, `/yt:follow-ups` … | `/yt:help` for the rest | the client's project |
| The Friday report to the founder | `/client-update` | | the client's round |
| Is an engagement healthy | `/client-health` (`--qbr` for a review) | `/client-update` | |
| Invoices, plan ends, notice dates | `/engagement-radar` | `/extension` | signed engagements |
| The plan is ending | `/extension` | `/close-out` if they stop | the round's timeline |
| The round closed, or the plan ended | `/close-out` | `/referrals` | |
| Ask happy clients and investors for intros | `/referrals` (`--log` when one comes in) | `/qualify` | won engagements |
| See the playbook and every asset | `/playbook` | `/export-assets` | |
| Change the brand | `/brand-update` | `/playbook` | the practice's website |
| Change the process, scripts, slides or templates | `/customise-playbook` | `/playbook` | |
| Editable .pptx and .docx, or into Drive | `/export-assets` | | |
| Turn event notes, posts or a list into signals (desk) | `/signal-intake` | | platform admin |
| Backfill signals from investors' recent deals (desk) | `/backfill-deal-signals` | | platform admin |

**Prospects are not in Yellowtail**, so the `yt` deal skills are for clients' rounds, not for the
practice's own selling. `/yt:portfolio-review` is every client's round side by side.

## When something has gone wrong

| Symptom | Likely cause | Fix |
| --- | --- | --- |
| No Yellowtail tools, or `whoami` fails | The connector isn't signed in (fine until a client signs) | `CONNECTORS.md`, then `/setup yellowtail` |
| A skill says "not the practice folder" | The session isn't in the folder `/setup` made | Open that folder, or run `/setup` here |
| A skill quotes no fee, or asks for the ICP again | No Yellowtail Raise profile yet | `/setup profile` |
| Assets in the wrong colours or fonts | The brand isn't set, or was set before a change | `/brand-update` |
| A customised script or slide went back to standard | The override is missing or stale after an update | `/customise-playbook check` |
| An asset opens a new link each time | Its link isn't recorded in `assets.csv` (or the startup's `startups/<slug>/assets.csv`) | `/playbook` republishes to the recorded links (`references/assets.md`) |
| A command the README lists is missing, or behaves as an older version did | The plugin is out of date | `claude plugin update yt-raise@yellowtail-raise` (and `yt`), then restart |

For anything about the client's round, connectors or the app itself, `/yt:help` has the rest.

## Output

Display: inline — one Yellowtail widget in the chat, cards under it (`${CLAUDE_PLUGIN_ROOT}/references/display.md` §2). A one-step question is answered with `show_results` on the read that answers it, the only card drawn (§ Only the answer is drawn).

Short, and the answer first.

```
**Best next step:** `/yt-raise:create-contract Lantern`
Lantern is still at Proposal in your CRM, so this saves the signed copy in
`startups/lantern/` and moves the row to Contract. If the signed proposal is the engagement, no
letter is needed.

**Before that:** nothing. The profile is in place.
**Then:** `/yt-raise:onboard-client Lantern` (row to Won, the client's Yellowtail project and round,
the founder invited, the welcome email), then `/yt-raise:kickoff-prep`.
**Needs:** Yellowtail for the client's project — connected.

Want me to run it?
```

- **The command, written out** with whatever the question supplied, in the form this environment
  shows (`/yt-raise:...`, `/yt:...` in Claude Code).
- **Why this one**, one or two lines, and whether it writes (cards, then approval) or only reads.
- **Before that**: the missing prerequisite as its own command; "nothing" when checked and fine;
  left out when not checked.
- **Then**: the next one or two, or for a multi-step job a numbered sequence of at most five.
- **Needs**: connectors and access that matter, and what still works without them.
- **Or**: one close alternative, when there is one.
- End with the offer to run it. Run it only on a yes.

**No question** → one line on where the practice stands (profile filled or not, startups per stage
in `crm/prospects.csv`, active clients, Yellowtail connected or not), the recommended next step (no
folder → `/setup`; no profile → `/setup profile`; an empty CRM → `/prospect`; startups waiting at a
stage → the command for that stage; active clients → `/client-health`), then the README's command table as a compact menu, one line
per stage of the journey.

## What comes next

The command it recommended, once the user says go.
