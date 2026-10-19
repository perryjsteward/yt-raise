# Assets, brand and customisations

The Yellowtail Raise playbook and every asset it links to ship inside this plugin and are built locally,
in each practice's brand, and in claude.ai each one is published once as a private artifact and
reused. This page is the reference for `/setup` (which publishes them first), `/playbook`, `/brand-update`,
`/customise-playbook`, `/export-assets`, and for every skill that fills a template for one client.

## Three layers

| Layer | Where | Who changes it |
| --- | --- | --- |
| **Standard assets** | `<plugin>/assets/` – `html/` (playbook, kits, templates), `decks/` (offer, kickoff: `deck.json` + one HTML file per slide), `docs/` (markdown templates), `brand/brand.json` (the Yellowtail Raise default brand) | Only plugin releases. Never edited by skills. |
| **Practice brand** | `<working folder>/.yt-raise/brand.json` – only the values that differ from the default (colours by role, fonts, logo, names) | `/brand-update` |
| **Practice customisations** | `<working folder>/.yt-raise/overrides/<same path as in assets/>` plus `overrides/manifest.json` (which standard version each copy started from) | `/customise-playbook` |

The build (`scripts/build_assets.py build`) takes each asset from `overrides/` if a copy exists,
else from the standard, applies the brand, rewrites links between assets to the built files, and
writes everything to `<working folder>/yt-raise-assets/` (build output, safe to delete).

Share `.yt-raise/` with the team (commit it to the practice's repo, or keep it in a shared folder)
so everyone builds the same playbook. Don't share `yt-raise-assets/`; rebuild it. The published
artifacts are listed in `assets.csv` in the practice folder (below), which the whole team reads.

The service brand is **Yellowtail Raise**; **Yellowtail Club** is the platform and core `yt`
plugin. Older default brand values (`Yellowtail`, `Yellowtail Club`, `YT Raise`) are normalised
to Yellowtail Raise on build. A practice's custom name, colours, fonts and overrides still apply.

## How branding is applied

- **Colours** are swapped by role: each role in `brand.json` has the standard hex (`base`) and the
  practice's hex (`value`). Every occurrence of the base hex in every asset becomes the value.
  The warm greys are not roles by default; add one to change it.
- **Fonts**: the three families (body, display, mono) are swapped by name, and the Google Fonts
  link is replaced.
- **Names**: "Yellowtail Raise" → the practice name; the brand marks (the logo text in headers and
  deck covers, "Yellowtail Raise" footers) → the company name; `yellowtail.club` as plain text →
  the website; "Jack" → the advisor's first name; the tagline. "Yellowtail" as the name of the
  platform in body copy stays.
- `derive-brand` computes all colour roles from an accent, ink and paper, and checks contrast
  (accent text on paper ≥ 4.5:1; text on the accent ≥ 4.5:1).

## Outputs

- HTML playbook, kits and templates (light/dark mode, mobile-friendly).
- Decks as a full-screen HTML viewer (arrow keys, N for notes, Print → PDF), a markdown outline with
  the speaker notes, and editable .pptx (the same design, needs `python-pptx`; see below).
- Documents as markdown, plus editable .docx in the practice's brand (needs `python-docx`).
- One client's filled copies in `yt-raise-assets/clients/<slug>/` (below).

## Output delivery

Every skill that builds or fills an asset hands it over the same way. Which way depends on the
session, not the skill.

**With an Artifact tool** (claude.ai, the desktop app), **each asset is its own private artifact,
made once and reused.** A skill never rebuilds something that is already published unless an update
was asked for (below), and a rebuild republishes to the **same URL**, so links people saved keep
working. Publishing is private by default, so it needs no yes of its own: approving the skill's card
(or just asking for the playbook) is enough. Never share an artifact, change who can see it, or pin
it unless the person asks.

### What each asset becomes

The title is always `<practice name> – <Asset>` (an en dash). The practice name is `practiceName` in
`.yt-raise/brand.json`, or **Yellowtail Raise** when there is no practice brand; the build's manifest gives
the exact title.

| Asset | Artifact |
| --- | --- |
| Playbook, Sales Kit, Delivery Kit, Reporting Kit, Snapshot Template, Close-out Template, **Asset Index** (a page linking to all the others) | an HTML artifact |
| Offer Deck, Kickoff Deck | from the **Slides** artifact type when this session lists one (editable, exports to .pptx and PDF); otherwise the built HTML deck viewer |
| Proposal Template, Engagement Letter Template, Onboarding Questionnaire, Extension Addendum | from the **Docs** artifact type when this session lists one (editable, exports to .docx and PDF); otherwise an HTML rendering of the markdown |

**Which types exist** is per account, so look once per run: Artifact `action: "list"`,
`scope: "types"`, and take the ones named Slides and Docs. To create from a type, publish with its
`type_url`, the `title` and `auto_open: "after_first_write"`, then fill it the way the result's
instructions say (the type's own store, a connector, or data files published to its `url`), from the
manifest's `source`: the deck's outline with its speaker notes (and its slides, `page`, for layout),
or the document's markdown. A later update follows the same instructions at the same `url`.

### The build manifest

`build --publish-manifest` writes `yt-raise-assets/publish.json`, one entry per asset it built, and
stages each asset's web page in `yt-raise-assets/_artifact/`:

| Field | What it is |
| --- | --- |
| `asset`, `title`, `type` | the asset's name, its artifact title, and `html`, `slides` or `docs` |
| `url` | its artifact URL, if `--urls` gave one |
| `page` | the HTML page to publish (also the fallback for a deck or document) |
| `source` | a deck's outline or a document's markdown: what a Slides or Docs artifact is filled from |
| `deliver` | the .pptx and .docx written: never published, sent as files only when asked (below) |
| `override` | whether the practice's own copy (`.yt-raise/overrides/`) was used |
| `linksTo`, `unresolved` | the other assets this page links to, and those it has no URL for yet |
| `secondPass` (top level) | the assets whose pages still link locally: republish them once every asset has a URL |

`--urls <file>` (a JSON object of asset name → artifact URL, written from the registry) points every
link between assets at those artifacts, anchors kept (`…/artifact/abc#pitch-card`). Links are never
left pointing at local files in a published page.

### The asset registry

The practice's artifacts are recorded in **`assets.csv` in the practice folder**
(`practice-folder.md`), not in Yellowtail (Perry, 19 Oct 2026). Columns `asset, artifact, type, built,
override, by`, one row per asset **per person who publishes them** (thirteen each, with the Asset
Index), since an artifact opens only for its publisher:

```csv
asset,artifact,type,built,override,by
Playbook,https://claude.ai/artifact/…,html,2026-10-16 09:42,yes,Perry
Offer Deck,https://claude.ai/artifact/…,Slides,2026-10-16 09:43,no,Perry
Playbook,https://claude.ai/artifact/…,html,2026-10-19 10:05,yes,Jack
```

**type** is `html`, `Slides` or `Docs`; **built** is when it was last published (UTC, to the minute:
how an edit made since is told apart); **override** is the manifest's `override`; **by** is who
published it. A person reads only their own rows (§ Done means published, yours, and every link
works); a teammate's are left as they are. Read and write it
as `practice-folder.md` § Reading and writing the files says; publishing needs no card (house rules
§2), so neither does recording it.

1. **Read it before building anything.** Every skill that builds, fills or exports an asset reads
   the registry first. A row is a published asset: open it, don't rebuild it.
2. **No `assets.csv`** (a first run, or a new folder) → Artifact `action: "list"` and match the
   person's artifacts by their **exact titles** from the table above. What matches counts as
   published. Write `assets.csv` on the first publish, including what the list found. An older
   "Yellowtail Raise assets" note in Yellowtail is read once, the same way, and copied into the file.
3. **Publishing for the first time** is two passes: `build --publish-manifest`, publish every entry
   (new artifacts), collect the URLs, write them to `yt-raise-assets/artifact-urls.json`, then
   `build --publish-manifest --urls yt-raise-assets/artifact-urls.json` and republish each asset in
   `secondPass` to its URL. Then write `assets.csv`.
4. **Republishing** an asset passes the registry's `url`. Read it first (Artifact `action: "read"`),
   as the Artifact tool requires, then publish to it: same URL, new content. Always build with
   `--urls` from the registry, so links stay right. Update the row's **Built** and **Override**.
5. **A URL that no longer works** (deleted, or a read that fails): publish a new one and replace the
   row, and say so: links to the old one are broken.
6. **Someone else's artifact.** The registry belongs to the practice, an artifact to whoever published
   it. A read that says you can't edit it → say whose it is, and offer to
   publish your own copy and repoint the row, or to leave it. Never repoint a row without a yes.
7. **Only what `build` or `fill` wrote** is published, which already carries `.yt-raise/brand.json`
   and `.yt-raise/overrides/`. Never publish a file from the plugin's `assets/` folder.

### Done means published, yours, and every link works

`/setup` and `/playbook` both end with this check, every run, before they open anything (Perry, 19
Oct 2026: Jack's playbook opened, but its links were 404s, and some assets were local HTML files
rather than artifacts). **An asset counts as published only when all of these hold:**

1. **It is an artifact.** Never a local file opened in a browser and never a `file://` path when the
   session has an Artifact tool. The thirteen assets are each a published artifact.
2. **It is the right kind.** Decks from the **Slides** type and documents from the **Docs** type
   wherever this account lists them (`action: "list"`, `scope: "types"`); the playbook, kits,
   templates and index are HTML artifacts. A deck or document published as plain HTML while the type
   exists is re-created from the type (a new artifact, its row repointed), so it can be edited.
3. **It is yours.** Artifacts are private to whoever published them, so a link to a teammate's opens
   as a 404 for you. Yours = its URL is among your artifacts (`action: "list"`, `scope: "mine"`), and a
   `read` of it works. Anything else (a teammate's row, a deleted artifact) is missing **for you**:
   publish your own and record it with your name in `by`.
4. **Every link in it opens.** Build with `--urls` from your rows, then run
   `build_assets.py check-links --urls yt-raise-assets/artifact-urls.json`. It must report `"ok": true`
   — no local link, no artifact that isn't one of yours — **before** any page is published; republish
   each page whose links changed, and run it again. Never hand over a page that failed it.

Only then open the Playbook artifact (`action: "open"`). The report says how many assets were
already fine, how many were published or re-created for this person, and that every link checked.
**No Artifact tool** (a terminal without one): say plainly that the assets are local files at
`yt-raise-assets/`, that a published, linked set needs claude.ai, the desktop app or Claude Code with
artifacts, and don't present the local files as published.

### Editing the assets

`/setup` publishes them; after that they are the practice's to edit (Perry, 19 Oct 2026):

- **Decks and documents** (from Slides and Docs) are edited **in place**, in the artifact itself.
- **The playbook, kits and templates** (HTML) are changed by asking Claude, which goes through
  `/customise-playbook`: the change is saved in `.yt-raise/overrides/` and republished, so it
  survives plugin updates and rebuilds.
- **An in-place edit is never overwritten without a yes.** Before republishing an asset, compare its
  last-updated time (Artifact `action: "list"`) with the registry row's **Built**. Updated later →
  it was edited: ask, offering (a) keep it as it is and skip it, (b) save the edits as the practice's
  copy (read it, then `/customise-playbook`, so the rebuild carries them), or (c) replace it with the
  rebuild. A brand update or plugin update asks the same, once, for every edited asset.

### When to rebuild

Reuse is the default. Rebuild and republish (to the same URLs) only when:

- the person says **update**, **rebuild** or **refresh**, or passes `--update` (optionally
  `--only <asset>`);
- **`/brand-update`** or **`/customise-playbook`** just changed something: each ends by republishing
  the assets it affected (the brand: all of them; a customisation: the assets it touched, plus any
  page whose links changed);
- `check-updates` reports a customised asset whose base changed in a plugin update: **offer** the
  rebuild (with `/customise-playbook check` to merge first); never force it;
- assets are **missing** from the registry: publish only those (then repoint the Asset Index and any
  page that links to them).

### Client copies

A filled kickoff deck, engagement letter, extension addendum, close-out report, proposal or Snapshot
carries one client's data, so `fill --publish-manifest` writes `<file>.publish.json` for **its own
private artifact**, titled `<Client> – <Asset>` (`Heatloop – Kickoff Deck`, `Heatloop – Proposal`),
never added to the practice's assets. Its `type` follows the same rule: the kickoff deck from Slides,
the letter, addendum and proposal from Docs where listed (else its `page`, the HTML rendering); the
Snapshot and the close-out report are HTML. Pass `--urls` so a link to the practice's playbook or kits
opens its artifact.

- **Where it is recorded.** In the startup's folder: `startups/<slug>/assets.csv`, the same columns
  plus `inputs` (one line on what it was filled from: "proposal accepted 12 Oct · kickoff 21 Oct ·
  plan end 21 Jan"). The Proposal, engagement letter and Snapshot are also the CRM row's `proposal`,
  `engagement_letter` and `snapshot` (`practice-folder.md`). Nothing about them goes into Yellowtail.
- **On a later run** for the same client, open the existing artifact. Refill and republish to the
  same URL (read first) only when the person asks or **the inputs changed** (new proposal terms, a
  moved date); then update the row's Built and Inputs.
- **What the founder gets** is a copy made to send: the .docx or PDF of the proposal or letter, or
  the Snapshot as a PDF or a private artifact the advisor chooses to share. The artifact is the
  advisor's editable working copy; never share it, or put its link in an email, without being asked.

### Office files

.pptx and .docx are made **only by `/export-assets`**, or when the person names that format ("as a
Word doc"), or where the file itself is the deliverable (`/onboard-client` attaches the questionnaire
as a .docx). A skill builds and fills with `--formats` that leave them out otherwise
(`--formats html` for `build`, `--formats html,md` for `fill`). Where a deck or document is already a
Slides or Docs artifact, the file comes from that artifact's own export, not a rebuild. When files are
made, send each with the session's file tool, or give the paths.

### PowerPoint and Word files

- **The slide HTML is the only definition of a slide.** `build_pptx` (in `scripts/deck_render.py`) has
  a headless Chrome/Chromium/Edge lay the branded slides out at 1920×1080. It then draws every box
  (fill, border, radius, shadow), text run (font, size, weight, colour, spacing, alignment), table and
  image as native PowerPoint shapes at the same place. Brand changes and `/customise-playbook` edits
  therefore reach the .pptx exactly as they reach the HTML, and a new slide needs no PowerPoint work.
  Speaker notes are the slide's `<aside>`, as before.
- `--pptx-mode design` (default) · `image` (each slide a full-bleed picture with its notes: exact, not
  editable) · `text` (the old text-only layout, which is also the fallback when no browser is found).
  The browser is `$YT_RAISE_CHROME`, Playwright's headless shell, or an installed Chrome, Chromium or Edge.
- Fonts: the .pptx names the brand's fonts with a serif/sans/mono hint, and its theme carries the
  brand's colours and fonts. Google Slides has the Google Fonts; PowerPoint needs them installed
  (`build_assets.py fonts --install`). `--pptx-fonts fallback` writes each font's `fallback` from
  `brand.json` instead, for a machine with none of them.
- The .docx is written on a reference template made from `brand.json` at every build: A4, the brand's
  fonts (their fallbacks in the font table, which Word uses where a font is missing), ink headings
  with an accent rule under the title, house-style tables, the practice's mark and website in the
  running head, and page X of Y.
- `build_assets.py visual-check` renders every built deck and its .pptx to PNG (Chrome, and LibreOffice
  → PDF) and fails a slide that differs by more than 8%, has text off the slide, out of its card or
  over other text, or was drawn in a substitute font. It also checks every .docx carries its
  markdown, including client copies in `clients/<slug>/`. Side-by-sides go in `yt-raise-assets/_check/`.
  CI runs it on every change to the plugin (`.github/workflows/yt-raise-assets.yml`).

### Without an Artifact tool

Claude Code, a terminal, any other host: build or fill without `--publish-manifest` and give the
paths. Nothing opens a browser. **Reuse applies here too:** if `yt-raise-assets/` already exists
and no update was asked for, don't rebuild; give the paths to what is there. The same applies if a
publish fails: say why, and hand over the local files.

## Filling a template for one client

Skills never copy a Google Drive template. They fill the plugin's own assets (or the practice's
override copy) with `fields` and `fill`:

```
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/build_assets.py" fields proposal-template
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/build_assets.py" fill proposal-template --values values.json
```

- **`fields <asset>`** prints JSON, one object per placeholder the asset uses, in document order:
  `[{"key": "client_name", "description": "..."}, ...]`. `"optional": true` marks a key that may
  stay blank (the questionnaire's answer cells, which the founder fills).
- **`fill <asset> --values <file> [--out <dir>]`**: the values file is one flat JSON object of
  key → string. The default output folder is `yt-raise-assets/clients/<slug>/`, the slug made from
  `client_name` (or `client`, or `client_legal_name`). It writes:

  | Asset | Files |
  | --- | --- |
  | `proposal-template`, `engagement-letter-template`, `extension-addendum`, `onboarding-questionnaire` | `proposal.md` / `engagement-letter.md` / … plus `.docx` (needs `python-docx`) |
  | `kickoff-deck` | `kickoff-deck.html` (presentable), `kickoff-deck.md` (outline with notes), `kickoff-deck.pptx` (needs `python-pptx`) |
  | `closeout-template`, `snapshot-template` | `closeout-report.html`, `investor-snapshot.html` |

  It prints JSON: `out`, `files` (paths written), `unfilled` (keys still to confirm), `left_blank`
  (optional keys left for the founder), `unused_values` (keys in the file the asset does not use),
  `skipped` (a .docx or .pptx not written because its library is missing), `pptx_mode` and
  `layout_issues` (§ PowerPoint and Word files) and `publish_manifest`
  (with `--publish-manifest`: its own manifest, § Client copies). A key with no value is
  written as **[to confirm: key]**; show the user the `unfilled` list and never send a document
  while it is not empty, unless they say so.
- The brand is applied exactly as `build` applies it, to the template only: a client's values are
  never rewritten.

**Placeholder format.** In the asset a blank is `{{snake_case_key}}` (`{{key|upper}}` prints the
value in capitals). Each key's description, and the label the unfilled build shows in its place
(`[Company]`, `[date]`), live in a sidecar next to the asset: `docs/<asset>.fields.json`,
`html/<asset>.fields.json`, `decks/kickoff/fields.json`. Two markers shape a filled copy:

- `<!--if track=Raise Now-->…<!--/if-->`: kept only when that key has that value (the proposal's
  timeline and fee row, the kickoff deck's timeline slide). Kept while the key is empty.
- `<!--tpl-->…<!--/tpl-->`: notes for whoever edits the template; `build` shows them, `fill` drops them.

Dates come from the round's Timeline in Yellowtail (milestones: kickoff, launch, outreach start,
calls start, lead term sheet, lead committed, legal close, plan end, extension notice); the
sidecars say which milestone each date key is.

A practice that adds a blank in its override (via `/customise-playbook`) writes it as `{{new_key}}`;
`fields` lists it with an empty description, or with one from an override copy of the sidecar at the
same path under `.yt-raise/overrides/`. `check-updates` flags an override made before 0.7.0, whose
blanks are still `[bracketed]`: `fill` leaves those as written until it is merged with the base.

## Script commands

`build_assets.py build | fields <asset> | fill <asset> --values <file> | derive-brand | list | init-override <asset> | diff <asset> | check-updates | reset <asset>`
– run with `--help` for options. `build` and `fill` take `--publish-manifest` and `--urls` (Output delivery). Asset names: `playbook`, `sales-kit`, `delivery-kit`,
`reporting-kit`, `snapshot-template`, `closeout-template`, `offer-deck`, `kickoff-deck`,
`proposal-template`, `engagement-letter-template`, `onboarding-questionnaire`, `extension-addendum`.
Fillable: `proposal-template`, `engagement-letter-template`, `extension-addendum`,
`onboarding-questionnaire`, `kickoff-deck`, `closeout-template`, `snapshot-template`.
