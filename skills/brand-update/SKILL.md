---
name: brand-update
description: Yellowtail Raise — Set the practice's brand for the Yellowtail Raise playbook and assets from a website and optional brand guidelines - accent colour and its derived tints with contrast checks, ink and paper colours, fonts (Google Fonts), logo, practice name, website and advisor name - saved to .yt-raise/brand.json, then every asset rebuilt and republished to its existing private artifact (same links), with artifact titles renamed to the practice. Shows a preview card first and writes on approval. Use when someone says "use our brand", "update the branding", "make the playbook match acme.vc", "here are our brand guidelines", or runs /brand-update.
argument-hint: "<website url> [guidelines file or notes]"
---

# Brand update

Every playbook, kit, deck and document is built from one brand file. This skill fills it from the
practice's own website and guidelines, so the whole pack looks like theirs.

Read `${CLAUDE_PLUGIN_ROOT}/references/assets.md` first.

## Steps

1. **Collect the sources.** The website URL (required), plus any guidelines the user gives: a PDF,
   an image, a Figma or Notion link, or plain notes ("our blue is #2F6BFF, we use Inter").
   The user's own guidelines win over anything read from the site.
2. **Read the brand from the site.** Fetch the home page and, if needed, one more page. Take:
   - **accent**: the main brand colour (buttons, links, logo), as a hex;
   - **ink**: the main text or dark background colour;
   - **paper**: the main light background (default `#FAFAF7` if the site is plain white; avoid pure
     white unless the guidelines say so);
   - **fonts**: body, display (headings) and mono, only if they are on Google Fonts. If a font isn't
     on Google Fonts, propose the closest Google Fonts match and say so;
   - **logo**: a hosted PNG or SVG URL if there is a clean one;
   - **names**: the practice name (what the service is called, e.g. "Acme Raise"), the company
     name, the website domain, and the advisor's first name (ask if you can't tell).
   State where each value came from. Never guess a colour you couldn't see: ask.
3. **Derive and check.** Run a dry run:
   ```
   python3 "${CLAUDE_PLUGIN_ROOT}/scripts/build_assets.py" derive-brand --accent "#HEX" \
     --ink "#HEX" --paper "#HEX" --name "Acme" --practice "Acme Raise" --website acme.vc \
     --advisor "Sara" [--body-font "Inter"] [--display-font "DM Serif Display"] \
     [--mono-font "JetBrains Mono"] [--logo-url URL] --dry-run
   ```
   It derives the accent's tints and the text colours to use on it, and prints contrast ratios.
   If the accent text colour on paper is under 4.5:1, it has already darkened it; say so.
4. **Card.** Show one card:
   ```
   ### Brand · Acme Raise (acme.vc)
   - Accent #2F6BFF (from the site's buttons) · text-on-light #2A55CC (4.9:1) · on-accent text #FFFFFF (4.5:1)
   - Ink #0B1020 · Paper #F7F8FB
   - Fonts · body Inter · display DM Serif Display · mono Geist Mono (unchanged)
   - Logo · https://acme.vc/logo.svg
   - Names · company Acme · practice Acme Raise · advisor Sara (replaces "Jack") · website acme.vc
   - Unchanged · the warm greys; "Yellowtail" where it names the platform
   ```
   If the user wants to see it first, preview in a scratch workspace: run the same `derive-brand`
   command without `--dry-run` but with `--workspace <scratch folder>`, then
   `build_assets.py --workspace <scratch folder> build --only playbook --formats html`. With an
   Artifact tool, publish that `playbook.html` as one private artifact titled "<Practice> – Brand
   preview" (not recorded in the registry); without one, give its path. Nothing in the real working
   folder or the registry changes.
5. **On approval**, run the same command without `--dry-run` (it writes `.yt-raise/brand.json`).
6. **Republish everything** — the brand touches every asset. Follow `/playbook`'s rebuild
   (`assets.md` § When to rebuild): read the `assets.csv` registry, build with `--urls` from
   it, and republish **every** asset to its existing URL (read first), so saved links keep working.
   A practice name that changed renames each artifact's title to "<new name> – <Asset>" in the same
   publish; update every row's `built` time. An asset edited in place since it was published is asked
   about first (`assets.md` § Editing the assets). Assets not yet
   published are published now. Without an Artifact tool: rebuild `yt-raise-assets/` and give the
   paths.

## Rules

- Only `.yt-raise/brand.json` is written. Never edit the plugin's assets.
- "Yellowtail" stays where it names the platform ("your CRM set up in Yellowtail"); only the brand
  marks, practice name, website, advisor name and tagline change. Say this on the card.
- Prices, fees and process text are not branding: those change through `/customise-playbook`.
- If the user wants a colour that fails contrast as text, keep it for fills and let the script's
  darker variant carry text. Explain in one line.

## What comes next

`/playbook` to open the republished assets, `/customise-playbook` for content, `/export-assets` for
editable .pptx and .docx files. Both follow the brand like the HTML does: the .pptx is drawn from the
branded slides, and the .docx is written on a template made from `brand.json`. Each font has a
`fallback` (body Arial, display Georgia, mono Courier New by default). That is what PowerPoint and
Word draw where the brand font is missing, so for a new font set it to a safe font of similar width.

## Output

Display: document — a private, Yellowtail-branded artifact; cards inline (`${CLAUDE_PLUGIN_ROOT}/references/display.md` §5). Yellowtail's reads draw nothing on the way; this output is the one thing shown (§ Only the answer is drawn).
