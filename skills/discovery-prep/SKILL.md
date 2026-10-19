---
name: discovery-prep
description: Yellowtail Raise — A one-page brief for a first call with a founder the advisor wants as a client - the startup brief (founders, rounds, traction, likely next round, why now, ICP fit, from Yellowtail first and then the web, every fact sourced), then the Sales kit's discovery guide filled in for this founder (the questions minute by minute, which track their answers would point to - Raise Now or Raise Ready, decided on the call, not before - the objections they are likely to raise with answers, and the red flags to listen for), the free Investor Snapshot offer with the Snapshot-walkthrough booking link, and what to log after the call. Reads the prospect from the practice folder (the CRM row, its activity and the startup's folder); saves the brief as startups/slug/discovery-prep.md only when asked. Use when the advisor says "prep my discovery call with Heatloop", "first call with Priya tomorrow", "discovery prep", "get me ready for the intro call", or "/discovery-prep".
argument-hint: "<startup name, website URL or founder name> [call date]"
---

# Discovery prep

The discovery call decides whether a founder becomes a client. The advisor's aim, as the Sales kit
puts it: understand the raise, recommend a track, and leave with the deck and a booked Snapshot
walkthrough. Listen for 20 minutes, pitch for 5. This skill puts everything for that on one page:
who they are, what to ask, what they will push back on, and what to do after.

Read `${CLAUDE_PLUGIN_ROOT}/references/house-rules.md` first, then
`${CLAUDE_PLUGIN_ROOT}/references/practice-folder.md` (where the prospect's row, history and
documents are), `${CLAUDE_PLUGIN_ROOT}/references/practice-profile.md` (ICP, services, tracks,
booking links, voice)
and `${CLAUDE_PLUGIN_ROOT}/references/prospecting-signals.md` (signals and scoring). The call guide
is the Sales kit's (`${CLAUDE_PLUGIN_ROOT}/assets/html/sales-kit.html`, the section with
`id="discovery-guide"`: the minute-by-minute guide, "Track decision rules", "Objections", "Red
flags"; also "The Snapshot offer" and "Post-discovery recap email"). Read those sections whole; if
the practice customised the kit (`.yt-raise/overrides/html/sales-kit.html`), read their copy.

## Tools

| Tool | For | Required |
| --- | --- | --- |
| practice.md | The profile: ICP, services, tracks, booking links, voice | yes |
| crm/prospects.csv | The prospect's row: stage, fit, source, founder, round, next step, notes | yes |
| crm/activity.csv | Its touches so far (how they came in, what was sent and said) | yes |
| startups/<slug>/research.md, notes.md, snapshot.md, discovery-prep.md | The research brief to reuse, other founders and call notes, a Snapshot already made, an earlier prep | if present |
| `search_companies` (`kind: "investor"`), `search_signals` | Its prior investors in the catalog, and investors active in its space lately | optional; Yellowtail connected |
| Calendar `search_events` | The call: date, time, who is joining | optional |
| Gmail `search_threads`, `get_thread` | The thread that led to the call | optional |
| Web search and fetch | Site, press, founders' profiles, filings | yes |
| startups/<slug>/discovery-prep.md | Save the brief, only if asked | on approval |
| Google Drive `create_file` | Save the brief as a Google Doc, only if asked | on approval |

## Steps

1. **Orient.** Read practice.md (`practice-folder.md` § Where it is). No profile: write the brief
   anyway, skip the fit score and the booking link, and say `/setup` would add them. Then the
   startup's row in crm/prospects.csv (by name, website or founder; say which matched) and its slug's
   lines in crm/activity.csv. No row: prep from the web alone and offer `/qualify` afterwards.
2. **The call.** With a calendar, find it (`search_events` for the startup or the founder's email):
   date, time, who joins. Otherwise the date the advisor gives, or none.
3. **The startup brief**, as `/research-prospect` steps 2–6 do it: the practice folder first (the
   CRM row, its activity lines, and startups/<slug>/research.md, which is reused and refreshed, not
   redone), then the web, every fact with its source and date. Yellowtail's investor catalog only for
   its prior investors and active investors in its space; not connected → say that part was skipped. Founders, rounds and
   who invested, traction as stated, the likely next round with its reasoning, why now, the ICP fit
   score. Keep it to the top third of the page: the call needs it at a glance. Contact details are
   not needed here; don't run the five-field contact search unless the advisor asks.
4. **The guide, filled in for this founder.** Take the kit's minute-by-minute guide and make each
   block specific:
   - **0–5 Intros**: the kit's framing line, plus one thing to mention that shows you did the work
     (their post, their last round, the person who introduced you).
   - **5–15 Their raise**: the kit's questions, with what you already know beside each and what
     you still need ("Is there a lead? — Kiln led the seed; ask if they'll follow"). Skip a question
     the brief already answers, and say why.
   - **15–20 Materials**: deck, model, data room, investor feedback so far; what the brief suggests
     to probe (a deck that hides revenue, an old model).
   - **20–25 Recommend a track**: the kit's **track decision rules** applied to what you know, as
     **"if they say … → recommend …"** lines, never a decision: "starting investor conversations
     within 4 weeks → Raise Now; close 4+ months away or the deck needs real work → Raise Ready;
     already talking to a lead → Raise Now, smaller tier-A list". The track is **decided on the
     call, with the founder, not before**; the brief may say which way the evidence leans and why.
     Then the offer deck's slides to walk through (the kit names 2–7).
   - **25–30 Next step**: the Snapshot ask, in the kit's words.
5. **Likely objections**, the two or three this founder is most likely to raise (from the brief:
   a founder who ran their last round alone will say "we'll do it ourselves"; a price-sensitive
   pre-seed company, "it's too expensive"), each with the kit's answer adapted to them and to the
   profile's own terms. Fees only as the profile states them; "no success fee" only if the profile
   says none.
6. **Red flags to listen for**: the kit's (wants a guarantee of money raised; won't take investor
   calls; won't share the deck or round details), plus any the brief raises (an advisor already
   engaged, a profile **Deal-breaker** that might apply).
7. **The Snapshot offer**: the kit's wording, and the profile's **Snapshot walkthrough** booking link
   to book the walkthrough on the call (`none yet` → "agree a time on the call"). A Snapshot already
   made (startups/<slug>/snapshot.md, or the row's `snapshot`) → say so and offer its walkthrough
   instead.
8. **After the call**, what to log:
   - the outcome in the CRM: `/qualify` to re-score and move the row (Qualified, or nurture with a
     dated next step), or a `call` line in crm/activity.csv with what you heard (call notes in
     startups/<slug>/notes.md);
   - the post-discovery recap email (the kit's, within 2 hours: their raise in three lines, the
     intake form, the deck, the walkthrough date, the track you recommend), via
     `/prospect-outreach`;
   - `/investor-snapshot` once the deck arrives.

## Output

Display: document — a private, Yellowtail-branded artifact; cards inline (`${CLAUDE_PLUGIN_ROOT}/references/display.md` §5). Yellowtail's reads draw nothing on the way; this output is the one thing shown (§ Only the answer is drawn).

One page, in this order, under about 600 words:

```
## Heatloop — discovery call, Tue 21 Oct 2026, 10:00 (Priya Shah, CEO; Tom Reid, CTO)
Fit 81 (hot) · ICP 42/50 · timing 39/50 · CRM row heatloop at Lead (source: inbound)

**The startup** — <what they do; rounds and investors; traction; likely next round; why now — each sourced>
**What we know already** — <how they came in; what they said in the thread>

**The call (30 min)**
0–5   <intro line + the one specific thing>
5–15  <questions, with what we know beside each>
15–20 <materials questions + what to probe>
20–25 Track · leaning Raise Ready (close target "mid 2027", deck last updated at seed) — decide on the call:
      if they want investor conversations within 4 weeks → Raise Now · otherwise → Raise Ready
25–30 Snapshot ask · book the walkthrough: <Snapshot walkthrough link>

**Likely objections** — "We'll do it ourselves" → <answer> · "Too expensive" → <answer>
**Red flags** — <list>
**After the call** — /qualify or a call line in the CRM · recap email within 2h (/prospect-outreach) · /investor-snapshot when the deck lands

Sources — 1. … · 2. …
```

## Optional writes (only when asked)

Nothing is written unless the advisor asks. Asked → one card:

- **the file** startups/<slug>/discovery-prep.md (an earlier one is replaced, and the card says so),
  with a `note` line in crm/activity.csv ("Discovery prep saved for 21 Oct call") and, if the row
  has no next step, `next_step` "Discovery call" and `next_step_on` the call date, shown before →
  after (`practice-folder.md` § Reading and writing the files); and/or
- **a Google Doc** in the profile's **Documents in Drive** folder (`create_file`, as
  `${CLAUDE_PLUGIN_ROOT}/references/drive-documents.md` §3 says, read back).

The report ends with the files changed (`startups/heatloop/discovery-prep.md: new · crm/activity.csv: +1`).

## What comes next

- After the call: `/qualify` to move the CRM row, `/prospect-outreach` for the recap email.
- `/investor-snapshot` when the deck arrives; `/create-proposal` after a good walkthrough.
