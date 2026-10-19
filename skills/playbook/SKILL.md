---
name: playbook
description: Yellowtail Raise — Open the Yellowtail Raise playbook and its whole asset set in your brand - the playbook, the sales, delivery and reporting kits, the Investor Snapshot and close-out templates, the offer and kickoff decks, the proposal, engagement letter, onboarding questionnaire and extension addendum, and an index. In claude.ai each is its own private artifact, made once, recorded in the folder's assets.csv and reused - decks as Slides and documents as Docs where those types exist; every run checks each asset is published as the user's own artifact (decks as Slides, documents as Docs) and that every link between them opens, publishes whatever is missing for them, then opens it; the first time it runs /setup; it rebuilds to the same links only on "update", never over an in-place edit without asking. Elsewhere it builds locally once. Use for "open the playbook", "show me the SOP", "where's the sales kit", "build the assets", "update the playbook", "rebuild in our brand", or runs /playbook.
argument-hint: "[asset, e.g. sales-kit] [--update [--only <asset>]]"
---

# Playbook

Everyone with this plugin gets the same playbook and assets, built from the standard versions the
plugin ships with, in their own brand. In claude.ai each asset is published once as its own private
artifact and reused after that; elsewhere it is built once into local files.

Read `${CLAUDE_PLUGIN_ROOT}/references/assets.md` first, **Output delivery** above all: the
registry, the titles, the types, when to rebuild.

## Steps

1. **Find the working folder and the practice.** Use the current working folder. `.yt-raise/`
   there holds the practice's brand and customisations; without it, say the standard brand is used
   (titles say "Yellowtail Raise") and that `/brand-update` sets theirs. Don't create anything yet. If
   `CLAUDE_PLUGIN_ROOT` is not set, find the plugin folder (the one containing
   `scripts/build_assets.py`).
2. **Find which assets are yours and published** (`assets.md` § Done means published, yours, and
   every link works). Read `assets.csv`; list the Artifact types once (`scope: "types"`, for Slides
   and Docs) and your artifacts (`scope: "mine"`). For each of the thirteen assets, your row is the
   one whose URL is among yours. It is **fine** when a `read` of it works and its kind is right
   (a deck from Slides, a document from Docs, where those types exist). Everything else — no row, a
   teammate's row, a deleted artifact, a deck or document published as plain HTML while the type
   exists — is **missing for you**. A row with no `assets.csv` at all: match your artifacts by their
   exact titles instead.
3. **Check for stale customisations.** Run
   `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/build_assets.py" check-updates`. A customised asset whose
   base changed in a plugin update → say which, and **offer** `/customise-playbook check` and then
   a rebuild. Don't rebuild because of it unasked.
4. **Decide: set up, fill the gaps, rebuild, or just check.**
   - **Nothing is published for you** and there is no `practice.md` → a first run: say so and run
     `/setup` from its start (Perry, 19 Oct 2026), which does all of this. Don't build here as well.
   - **Anything is missing for you** (step 2) → publish those (step 5) — no question needed, it is
     your own private copy — then repoint every page that links to them.
   - **Rebuild** → the person said update, rebuild or refresh, or passed `--update` (with `--only
     <asset>`, just that one, plus the pages whose links it changes). `/brand-update` and
     `/customise-playbook` come here at their end.
   - **All thirteen fine and no update asked for** → still run the link check (step 6) on a build
     with your URLs; a page that fails it is republished. Then open.
5. **Build and publish** (with an Artifact tool):
   - Write your URLs to `yt-raise-assets/artifact-urls.json` (asset name → URL, your rows only) and
     run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/build_assets.py" build --formats html --publish-manifest --urls yt-raise-assets/artifact-urls.json`
     (add `--only <a,b>` for a partial build; add `asset-index` to `--only` whenever the set of
     URLs changed).
   - **An asset edited in place** since it was published (`assets.md` § Editing the assets) is not
     overwritten: ask first, offering to keep it as it is, save the edits as the practice's own copy,
     or replace it.
   - Publish each entry of `yt-raise-assets/publish.json` as `assets.md` says: an HTML page, or a
     deck **from the Slides type** and a document **from the Docs type** where they exist (never a
     plain HTML page for those), titled as the manifest says. An entry with a `url` is read, then
     republished to that URL; one without is new.
   - New URLs → add them to `artifact-urls.json`, build again with `--urls`, and republish every page
     in `secondPass` and every page that links to a new one.
   - Write `assets.csv`: your rows, with your name in `by` (create it the first time).
6. **Check every link, then open.** Run
   `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/build_assets.py" check-links --urls yt-raise-assets/artifact-urls.json`.
   It must print `"ok": true`. A `local link` or `an artifact that isn't in this registry` → that page
   was built before its target had your URL: build it again with `--urls`, republish it, and run the
   check again (twice at most, then report what still fails — never open a playbook with a broken
   link and call it done). When it passes, open the Playbook artifact (Artifact `action: "open"`;
   the asset asked for, if they named one) and list the others by name.
7. **Without an Artifact tool**: if `yt-raise-assets/` exists and no update was asked for, don't
   rebuild; give the paths to `yt-raise-assets/playbook.html` and `index.html`, and say plainly that
   these are local files, not published artifacts (`assets.md` § Done means published). Otherwise run
   `build_assets.py build` (all formats; `--only <name>` for one asset) and give the same paths.
   If `python-pptx` or `python-docx` is missing, the script says so and skips those files; offer
   `pip install python-pptx python-docx`. Each .pptx line says its mode: **design** (the HTML's
   layout as editable shapes) unless no Chrome/Chromium/Edge was found, when it is the text-only
   fallback. Say so in the report if it was not design.
8. **Report** in a few lines: which assets were already fine, which were published, re-created as
   Slides or Docs, or republished for you, that every link was checked (`check-links`: N links, all
   open), which use the practice's overrides, and anything skipped (a type not available, a library
   missing, a URL that had to be replaced). Don't paste URLs: the artifact cards show them.

## Output

Display: document — a private, Yellowtail-branded artifact; cards inline (`${CLAUDE_PLUGIN_ROOT}/references/display.md` §5). Yellowtail's reads draw nothing on the way; this output is the one thing shown (§ Only the answer is drawn).

- With an Artifact tool: thirteen private artifacts, "<Practice> – Playbook", "– Sales Kit",
  "– Delivery Kit", "– Reporting Kit", "– Snapshot Template", "– Close-out Template", "– Offer
  Deck", "– Kickoff Deck", "– Proposal Template", "– Engagement Letter Template", "– Onboarding
  Questionnaire", "– Extension Addendum" and "– Asset Index", linked to each other by their
  artifact URLs, and recorded in `assets.csv` in the practice folder.
- Without one: `yt-raise-assets/index.html`, the pages, `decks/*.html|.pptx`, `docs/*.docx|.md`.

The HTML decks present full-screen (arrow keys, N for speaker notes, Print to PDF). A Slides deck
or Docs document is edited in place and downloads as .pptx, .docx or PDF from the artifact.

## Rules

- Reuse first. Never rebuild what the registry holds unless an update was asked for or a skill
  above says so; republish to the same URL every time.
- Never edit files in the plugin's `assets/` folder; they are the standard versions and are
  overwritten by plugin updates. Practice changes go through `/customise-playbook`.
- `yt-raise-assets/` is build output: safe to delete. Tell people to change `.yt-raise/`, not the
  built files or the artifacts, for anything they want to keep: the next update overwrites both.

## What comes next

- `/setup profile` for the profile (ICP, fees, booking links) the other skills read.
- `/brand-update <url>` to apply the practice's brand (it republishes everything).
- `/customise-playbook` to change the process, scripts or templates (it republishes what changed).
- `/playbook update` after a plugin update, once `check-updates` is clear.
- `/export-assets` for editable .pptx and .docx files.
