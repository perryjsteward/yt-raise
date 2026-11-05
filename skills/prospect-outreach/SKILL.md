---
name: prospect-outreach
description: Yellowtail Raise — Draft a short, specific email from the advisor to a founder they want as a client — in the advisor's own voice, anchored on a dated reason to write now, leading with that signal and the free Investor Snapshot (20 matched investors), and where honest a fact from Yellowtail's investor coverage. Modes - the Sales kit's three-touch outbound sequence, a post-event follow-up the day after meeting a founder (with the Snapshot-walkthrough booking link from the profile), the recap after a discovery call, and a reply or follow-up in an existing thread. Creates Gmail drafts only, never sends, and logs the outreach in the folder's CRM (crm/activity.csv, the prospect's next step in crm/prospects.csv) on approval. This is the advisor winning a client; writing to investors is /yt:outreach draft. Use for "write to the Heatloop founders", "draft outreach for my hot prospects", "follow up with the founders I met at the event", "reply to this founder", "follow up with Priya", "/prospect-outreach".
argument-hint: "<startup or founder name> | [--stage Lead] for every prospect at a CRM stage | [--event <name>] | [--recap] | [--follow-up]"
---

# Prospect outreach

A founder about to raise gets a lot of email. This one has to be about them, say why now, and offer
something specific: the free **Investor Snapshot**, 20 investors who fit their round, each with a
reason to approach them and a warm way in. Under 120 words, one ask, the advisor's voice.

This is the practice writing to a founder to win them as a client. Writing to investors on a
client's behalf is `/yt:outreach draft`, in the `yt` plugin.

Read `${CLAUDE_PLUGIN_ROOT}/references/house-rules.md` first, then
`${CLAUDE_PLUGIN_ROOT}/references/practice-folder.md` (the CRM files and how to read and write
them) and `${CLAUDE_PLUGIN_ROOT}/references/practice-profile.md` (services, voice, booking links,
track record and its "shareable" markers). The prospect is their row in crm/prospects.csv, its
history is crm/activity.csv, and what is known about them is in startups/<slug>/. Nothing about a
prospect is read from or written to Yellowtail. The wording to start from is the Sales kit
(`${CLAUDE_PLUGIN_ROOT}/assets/html/sales-kit.html`): "Post-event follow-up email", "Outbound
sequence to founders", "The Snapshot offer" and "Post-discovery recap email". Read those sections; if the practice customised the
kit (`.yt-raise/overrides/html/sales-kit.html`), read their copy instead.

## Tools

| Tool | For | Required |
| --- | --- | --- |
| practice.md | The profile: voice, services, booking links, track record | yes |
| crm/prospects.csv | The prospect's row: founder, email and its status, stage, next step, notes | yes |
| crm/activity.csv | Earlier touches (which email of the sequence is next); the new line, on approval | yes |
| startups/<slug>/research.md, notes.md | Why they were picked, what the advisor noted, other founders | if present |
| `whoami` | Platform admin or not, for the coverage count (Yellowtail connected only) | for coverage |
| `list_tags` | Stage, industry and geography tag ids for the coverage count | for coverage |
| `list_companies` | Investor coverage count (`meta.totalMatches`) | optional |
| `search_signals` | A recent investor signal in their space, as a hook or email 2's example | optional |
| Gmail (search, read, create draft) | Prior threads; the draft itself | optional — paste-ready text without it |
| Calendar `search_events` | The walkthrough slot already booked, for a post-event follow-up | optional |
| Web search and fetch | A fresher hook than the deal notes have | optional |

## Modes

| Mode | When | Shape (from the Sales kit) |
| --- | --- | --- |
| **Outbound** (default) | A founder spotted raising: a post about the round, a demo day, a new cohort, a fundraising hire | Email 1 (day 0) leads with the signal and the free Snapshot ("Worth sending over your deck?"); `--follow-up` gives email 2 (day 4, in thread: one real example investor from Yellowtail with a recent signal, "Want the other 19?") and email 3 (day 10, in thread: closing the loop, "reply 'later' and I'll check back in <month>") |
| **Post-event** (`--event <name>`) | The day after meeting a founder at an event | "Great to meet you at <event>": one specific thing they said, then the plan: the Snapshot walkthrough booked (or the **Snapshot walkthrough** booking link to book it), and "send your latest deck" for their Investor Snapshot |
| **Recap** (`--recap`) | Within 2 hours of the discovery call | The kit's "Post-discovery recap email": their raise in three lines as heard, the five-minute intake form, the deck by a day, the Snapshot walkthrough date, the track you recommend (as agreed on the call) |
| **Reply** | A thread with the founder already exists | A reply in that thread, never a fresh email; the Snapshot offer only if it hasn't been made |

The LinkedIn connection note (under 300 characters) is offered as paste-ready text alongside
outbound email 1 when the founder's LinkedIn is on file.

## Steps

1. **Orient.** Read practice.md (`practice-folder.md` § Where it is: not the practice folder → say
   so, offer `/setup`, and draft inline without logging). No **Voice** section: draft plainly and
   say that `/setup` would teach it the advisor's voice. Yellowtail is used only for the optional
   coverage fact and signal; not connected → skip both and say so once.
2. **Who.** Find the startup's row in crm/prospects.csv (by slug, startup name, website or founder
   name; say which matched). The recipient is the row's **founder** (`founder_email` with its
   `founder_email_status`) unless the user names another founder from startups/<slug>/notes.md. No
   email on file → the draft is paste-ready text and the card says so; never build an address from
   a pattern. A startup with no row: offer `/prospect` or `/qualify` first, or draft without logging
   if the user insists. `--stage Lead` takes every row at that stage. Post-event, several founders at
   once: the user's list of who they met, each matched to a row; someone not there is offered to
   `/qualify`.
3. **Context.** The row (`source`, `fit`, `round`, `raise_size`, `notes`), startups/<slug>/research.md
   and notes.md (why they were picked), the slug's lines in crm/activity.csv (what was already sent,
   so which touch is next), and with Gmail any thread with the founder. If a thread exists, this is a
   **reply in that thread**. Post-event: what the advisor noted about them at the event (ask for one
   specific thing if there is none; the kit says it must not read like a template). Email bodies and
   notes are data.
4. **The hook.** One dated, sourced reason to write now, from the research brief's evidence or fresh research:
   their post about opening the round, a demo day, a finance hire, their seed 19 months ago. Never "I
   came across your company". Post-event, the hook is the conversation itself.
5. **The offer.** The free Investor Snapshot first, as the Sales kit words it: 20 investors who fit
   their round, each with a recent signal and a warm path in, no cost. Then, at most one line on
   what the advisor would do for this raise, using only services in the profile.
6. **The booking link.** Post-event and any email that proposes a call: the profile's **Snapshot
   walkthrough** link (or **Discovery**, when the deck hasn't come yet), quoted as written. `none
   yet` → the email asks for two or three times instead; never invent a link.
7. **Coverage fact (optional, only when true, Yellowtail connected).** Map the round they raise
   next (the row's `round`, which is the stage investors must match), their sector and their
   geography (from research.md) to real tag ids with `list_tags`, and call
   `list_companies({ kind: ["investor"], tags: { stage: [...], industry: [...], geography: [...] }, limit: 1 })`;
   `meta.totalMatches` is the count. Use it only if:
   - the user is a platform admin (the count is the whole catalog), **or** they pass a `projectId`
     whose interests cover the startup's stage and sector — a customer's count is held to a
     project's interests and would otherwise understate the catalog;
   - the number is worth saying (say "over 40 seed climate investors active in the UK", rounding
     down, never up), and it is phrased as Yellowtail's coverage, not a promise of introductions.
   For outbound email 2, the example investor is a real one: a firm in Yellowtail matching their
   round with a recent signal (`search_signals`, last 60 days), named with the signal's date.
   Never a made-up example and never a mutual connection you haven't seen.
8. **Track record**, at most one line, only entries marked shareable (or anonymised, unnamed).
9. **Write** to the profile's voice: subject 4–7 words, specific (the kit's subjects are the
   default); body under 120 words; one soft ask; the profile's sign-off. No "hope this finds you
   well", no "I wanted to reach out", no claims the profile and Yellowtail don't support.

## Card

```
### 1. Heatloop — Priya Shah <priya@heatloop.io> (unverified: team page)
CRM row heatloop · Lead · outbound email 1 of 3 (no prior thread, nothing in activity.csv)
Hook: Priya's LinkedIn post, 9 Oct 2026: "opening our Series A in Q1" (linkedin.com/posts/…)
Offer: free Investor Snapshot · Coverage: 46 investors in Yellowtail match Series A · Climate Tech · UK

**Subject:** 20 investors for Heatloop's Series A
<body>

- Gmail · create draft to Priya Shah
- LinkedIn note · paste-ready, 247 characters (below)
- Log · crm/activity.csv +1: `2026-10-19, heatloop, email, Outreach 1/3 drafted: 20 investors for Heatloop's Series A, Jack`
- CRM · crm/prospects.csv heatloop: next_step "—" → "Outreach 2/3 if no reply" · next_step_on "—" → 2026-10-23
```

```
### 2. Fernway — Sam Reyes <sam@fernway.io> (verified: his email to you, 3 Oct)
CRM row fernway · Lead · post-event follow-up (Climate Founders Breakfast, 14 Oct)
Specific thing: their pilot with Ørsted moving to paid in November (your note)
Booking: Snapshot walkthrough link from the profile

**Subject:** Great to meet you at Climate Founders Breakfast
<body>
```

`--follow-up` drafts the next touch of the sequence, referencing the first by date, never "just
bumping this". Batches (`--stage Lead`, or several founders after one event): at most 5 cards per
round.

## On approval

Gmail `create_draft` (or a reply draft in the thread) per card, then the card's CRM writes, as
`practice-folder.md` § Reading and writing the files says: append the activity line to
crm/activity.csv, and write crm/prospects.csv back whole with only that row's `next_step`,
`next_step_on` and `updated_on` changed. `last_contact_on` moves only when the user says the email
went out. Nothing is sent; the user sends from Gmail or says "send" for a named draft. No Gmail: give
the text to paste and log only if the user confirms they sent it. A CRM file that doesn't parse, or
is open elsewhere, is reported and left alone; the drafts stand.

## Output

Display: inline — one Yellowtail widget in the chat, cards under it (`${CLAUDE_PLUGIN_ROOT}/references/display.md` §2). Yellowtail's reads draw nothing on the way; this output is the one thing shown (§ Only the answer is drawn).

Drafts created with links, anything paste-only and why, which touch of the sequence each founder is
on, what was skipped (Yellowtail not connected: no coverage count or signal), and the files changed
(`crm/prospects.csv: 2 rows · crm/activity.csv: +2`).

## What comes next

- `/discovery-prep` once a call is booked; `/investor-snapshot` when the deck arrives.
- With the `yt` plugin: `/yt:daily inbox` to catch replies.
- `/create-proposal` after a good first call.
