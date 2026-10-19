---
name: export-assets
description: Yellowtail Raise — Produce the editable Yellowtail Raise files for sharing - the offer and kickoff decks as .pptx (PowerPoint or Google Slides) and the proposal, engagement letter, onboarding questionnaire and extension addendum as .docx (Word or Google Docs) - in the practice's brand, as files or a zip, and on approval uploads them to a Google Drive folder (converted to Google Slides and Docs when the Drive connector supports it). Reads the practice folder's asset registry (assets.csv) first; where a deck or document is already a Slides or Docs artifact, exports from it instead of rebuilding. The only skill that makes .pptx and .docx unasked. Use when someone says "send me the decks", "export the assets", "I need the proposal as a Word doc", "put the templates in Drive", "give the team the slides", or runs /export-assets.
argument-hint: "[decks|docs|<asset>|all] [--zip] [--drive <folder>]"
---

# Export assets

For people who will edit or share files rather than open the artifacts: the decks and documents as
editable Office files, in the practice's brand. Everywhere else the assets are private artifacts;
this skill is where .pptx and .docx are made.

Read `${CLAUDE_PLUGIN_ROOT}/references/assets.md` first, **Output delivery** especially.

## Steps

1. **Read the registry** (`assets.csv` in the practice folder; none → Artifact `action: "list"` by exact
   title). For each deck and document asked for (default `all`: both decks and the four documents),
   see what it is published as.
2. **Slides or Docs artifact → export from it.** It is the editable copy, and may hold edits the
   build doesn't. Use the type's own export where this session can call it (a Docs connector's
   export to .docx, a Slides export to .pptx), and send the file. Where only the person can trigger
   the download, say so per asset ("open the Offer Deck artifact → Download → PowerPoint") and don't
   rebuild it unless they ask for the built version.
3. **HTML artifact, or not published → build it**, Office formats only:
   - decks → `build_assets.py build --only offer-deck,kickoff-deck --formats pptx`
   - docs → `build_assets.py build --only proposal-template,engagement-letter-template,onboarding-questionnaire,extension-addendum --formats docx`

   (`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/build_assets.py" …`; install `python-pptx` /
   `python-docx` first if the script says they are missing.) No `--publish-manifest`: an export
   publishes nothing and never touches the registry or the artifacts. The decks are drawn in
   **design** mode (the HTML's layout as editable shapes), which needs Chrome, Chromium or Edge; the
   script prints the mode it used next to each .pptx. If it fell back to **text** (no browser), say
   so and offer to rerun once one is installed, or `--pptx-mode image` for an exact but uneditable
   copy. For someone presenting from a machine without the brand's fonts, add `--pptx-fonts fallback`
   (or give them `build_assets.py fonts`, which downloads the fonts to install).
4. **Hand over** each file with the session's file tool, or give the paths.
5. **Package** with `--zip`: the exported files in `yt-raise-assets-export-<YYYY-MM-DD>.zip` in the
   working folder.
6. **Drive** with `--drive <folder name or link>`, only if a Google Drive connector is available:
   show a card listing the files and the target folder, and on approval upload each one. Where the
   connector can convert on upload, convert .pptx to Google Slides and .docx to Google Docs (keep the
   original otherwise). Never share the folder with anyone unless asked; then card first.
7. **Report** briefly: which files came from an artifact's export, which were built, which only the
   person can download, and the Drive links if uploaded. No artifact URLs: the cards show them.

## Notes for the user (say once, briefly)

- A built .pptx is the HTML deck's design, slide for slide, with every word editable and the same
  speaker notes. It names the brand's fonts: Google Slides has them; PowerPoint needs them installed
  (`build_assets.py fonts --install`) or it substitutes the fallbacks. Say which mode was used if it
  was not design. A Slides artifact's export keeps its own layout.
- Edits made to exported files are one-off. Changes the whole team should get go through
  `/customise-playbook`, which republishes the artifacts.
- The engagement letter is a draft until the practice's lawyer approves it.

## What comes next

`/customise-playbook` for lasting changes, `/playbook` to open the artifacts.

## Output

Display: document — a private, Yellowtail-branded artifact; cards inline (`${CLAUDE_PLUGIN_ROOT}/references/display.md` §5). Yellowtail's reads draw nothing on the way; this output is the one thing shown (§ Only the answer is drawn).
