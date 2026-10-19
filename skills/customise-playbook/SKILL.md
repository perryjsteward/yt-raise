---
name: customise-playbook
description: Yellowtail Raise — Tailor the Yellowtail Raise playbook and its assets to how this practice works - change stages, steps, timings, prices, KPIs, scripts, email templates, deck slides, the proposal or questionnaire wording - by chat, saved as the practice's own copies in .yt-raise/overrides so plugin updates never wipe them. Shows the change before writing, then republishes the changed assets to their existing private artifacts (same links); can list every difference from the standard and merge plugin updates into customised copies. Use when someone says "change the playbook", "our extension price is different", "add a step to stage 3", "rewrite the cold email", "edit the pricing slide", "what have we changed from the standard", "update our playbook after the plugin update", or runs /customise-playbook.
argument-hint: "[what to change] | diff [asset] | check | reset <asset>"
---

# Customise playbook

The plugin ships the standard Yellowtail Raise playbook and assets. A practice that works differently
changes its own copies: the standard stays intact, updates keep arriving, and anyone can see what
this practice does differently.

Read `${CLAUDE_PLUGIN_ROOT}/references/assets.md` first.

## Which asset holds what

| Change | Asset | File(s) under `assets/` |
| --- | --- | --- |
| Process, stages, steps, commands, timings, KPIs, setup | `playbook` | `html/playbook.html` |
| Event pitch, discovery guide, walkthrough, proposal emails, Calendly, e-sign | `sales-kit` | `html/sales-kit.html` |
| Welcome, kickoff script, outreach sequence, warm intros, prep brief, replies, negotiation | `delivery-kit` | `html/delivery-kit.html` |
| Friday report, renewal and extension emails, close-out emails | `reporting-kit` | `html/reporting-kit.html` |
| Snapshot layout | `snapshot-template` | `html/snapshot-template.html` |
| Close-out report layout | `closeout-template` | `html/closeout-template.html` |
| Offer deck slides (pitch, pricing, KPIs…) | `offer-deck` | `decks/offer/deck.json`, `decks/offer/slides/<id>.html` |
| Kickoff deck slides | `kickoff-deck` | `decks/kickoff/…` |
| Proposal wording, fees table | `proposal-template` | `docs/proposal-template.md` |
| Engagement letter (legal) | `engagement-letter-template` | `docs/engagement-letter-template.md` |
| Onboarding questionnaire | `onboarding-questionnaire` | `docs/onboarding-questionnaire.md` |
| Extension addendum | `extension-addendum` | `docs/extension-addendum.md` |

A change usually touches more than one asset: a new price appears in the playbook (setup and
profile answers), the offer deck's pricing slide, the proposal's fees section and possibly the
engagement letter. Find every place with a search across the assets (the base and any existing
overrides) and change them together, so the pack stays consistent. Say which assets you will touch.

## Steps

1. **Understand the change.** Restate it in one line. If it changes money, terms or legal wording,
   say so explicitly; the engagement letter must only change with the practice's lawyer's approval,
   so for that file make the change only if the user confirms the lawyer has approved the wording.
2. **Make sure there is an override.** For each asset to change:
   `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/build_assets.py" init-override <asset>`
   (copies the standard version into `.yt-raise/overrides/` and records which base it came from;
   it does nothing if a copy already exists).
3. **Edit the override files** in `.yt-raise/overrides/…` with targeted edits. Keep the structure,
   classes and styles intact; change text and content. For slides keep every inline style and the
   1920×1080 layout; for a new slide, copy a similar one, give it a new id and add the id to
   `deck.json`'s `order`.
4. **Show the change** before saving if it is more than a line or two:
   `build_assets.py diff <asset>` gives the full difference from the standard; show only the part
   you changed, as before → after.
5. **Republish** the touched assets (`assets.md` § When to rebuild). Read the `assets.csv`
   registry, then `build_assets.py build --formats html --only <a,b> --publish-manifest --urls
   yt-raise-assets/artifact-urls.json` (the registry's URLs) and republish each to its existing URL,
   reading it first; one not yet published is published and added to the registry. Update each
   row's Built date and set Override to yes. A slide or document that is a Slides or Docs artifact
   is updated through that type, as on first publish. Without an Artifact tool: the same build
   without the manifest, and the paths.
6. **Summarise**: what changed, in which assets, which artifacts were republished, and that it
   survives plugin updates.

## Other modes

- **`diff [asset]`** – what this practice has changed from the standard. Without an asset, run
  `build_assets.py list` first and diff each customised one. Summarise in plain words; don't dump
  the raw diff unless asked.
- **`check`** – after a plugin update (or when `/playbook` reports a stale override): `build_assets.py check-updates`. For each stale override,
  compare the old and new standard (the plugin's git history or CHANGELOG if available) and the
  practice's copy, then propose a merged version that keeps the practice's changes and takes the
  standard's improvements. Show it, save on approval, then re-run `init-override` bookkeeping by
  saving the merged file (the manifest's base hash updates when you run
  `build_assets.py init-override <asset>` again after merging). Then republish the merged assets,
  as step 5.
- **`reset <asset>`** – go back to the standard version: `build_assets.py reset <asset>`, after the
  user confirms; their changes to that asset are lost. Then republish it (Override → no).

## Rules

- Never edit the plugin's `assets/`. Only `.yt-raise/overrides/` changes.
- Fees and prices must stay consistent across the playbook, the offer deck, the proposal template
  and the practice profile (`/setup`). If the profile holds fees, offer to update it too.
- Hand-edited .pptx/.docx files, and edits made directly in a published artifact, are one-off and
  are overwritten on the next republish. Changes everyone should get belong here.

## What comes next

`/playbook` to open the republished assets, `/export-assets` for editable .pptx and .docx files.

## Output

Display: document — a private, Yellowtail-branded artifact; cards inline (`${CLAUDE_PLUGIN_ROOT}/references/display.md` §5). Yellowtail's reads draw nothing on the way; this output is the one thing shown (§ Only the answer is drawn).
