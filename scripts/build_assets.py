#!/usr/bin/env python3
"""Build the Yellowtail Raise playbook and asset pack in the practice's own brand.

Sources
  <plugin>/assets/                 base assets shipped with the plugin (never edited by users)
  <workspace>/.yt-raise/brand.json brand overrides (written by /yt-raise:brand-update)
  <workspace>/.yt-raise/overrides/ edited copies of assets (written by /yt-raise:customise-playbook)

Output
  <workspace>/yt-raise-assets/     index.html, playbook.html, kits, decks (.html viewer + .pptx), docs (.docx + .md)

Commands
  build [--only NAME[,NAME]] [--formats html,pptx,docx] [--out DIR] [--publish-manifest [--urls FILE]]
  fields NAME               the asset's placeholders as JSON: [{"key": ..., "description": ...}]
  fill NAME --values FILE [--out DIR] [--formats ...]
                            the asset filled for one client, in yt-raise-assets/clients/<slug>/;
                            prints JSON: the files written and the keys still to confirm
  --publish-manifest        (build, fill) also write publish.json: one entry per artifact with its title,
                            type (html, slides, docs), web page, source and Office files, for a claude.ai
                            Artifact publish (references/assets.md, "Output delivery"); build stages each
                            page in yt-raise-assets/_artifact/
  --urls FILE               (build, fill) asset name -> artifact URL, from the asset registry: links
                            between assets point at those artifacts instead of local files
  derive-brand --accent HEX [--ink HEX] [--paper HEX] [--name NAME] [--practice NAME]
               [--website DOMAIN] [--advisor NAME] [--body-font F] [--mono-font F]
               [--display-font F] [--logo-url URL] [--dry-run]
  list                      list every asset and whether it has an override
  init-override NAME        copy a base asset into .yt-raise/overrides for editing
  diff NAME                 unified diff of an override against the current base
  check-updates             overrides whose base changed since they were created
  reset NAME                remove an override (base is used again)
  check-links [--urls FILE] [--out DIR]
                            before publishing: every link in the staged pages (yt-raise-assets/_artifact/)
                            must open in an artifact. Fails on a relative or local link (a 404 once
                            published) and on an artifact link that isn't one of the URLs in FILE (an
                            asset that is someone else's, or gone). Prints JSON; exit 1 on any problem.

Placeholders (fillable assets: proposal-template, engagement-letter-template, extension-addendum,
onboarding-questionnaire, kickoff-deck, closeout-template, snapshot-template)
  {{key}}                   a named blank; {{key|upper}} prints the value in capitals
  <asset>.fields.json       next to the asset (decks/kickoff/fields.json): each key's description and
                            the label `build` shows in its place, e.g. [Company]
  <!--if key=Value-->...<!--/if-->   kept by `fill` only when the key has that value (track=Raise Now)
  <!--tpl-->...<!--/tpl-->           template notes: `build` shows them, `fill` drops them
  A key with no value is written as [to confirm: key] (an optional key stays blank).

Run from the practice's working folder (or pass --workspace). Python 3.9+.
Optional: python-pptx (decks as .pptx), python-docx (docs as .docx).
"""
import argparse, colorsys, difflib, hashlib, html, json, os, re, shutil, subprocess, sys
from html.parser import HTMLParser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import deck_render  # noqa: E402  (next to this script)

PLUGIN = Path(__file__).resolve().parent.parent
ASSETS = PLUGIN / "assets"

HTML_ASSETS = {
    "playbook": "html/playbook.html",
    "sales-kit": "html/sales-kit.html",
    "delivery-kit": "html/delivery-kit.html",
    "reporting-kit": "html/reporting-kit.html",
    "snapshot-template": "html/snapshot-template.html",
    "closeout-template": "html/closeout-template.html",
}
DECKS = {"offer-deck": "decks/offer", "kickoff-deck": "decks/kickoff"}
DOCS = {
    "proposal-template": "docs/proposal-template.md",
    "engagement-letter-template": "docs/engagement-letter-template.md",
    "onboarding-questionnaire": "docs/onboarding-questionnaire.md",
    "extension-addendum": "docs/extension-addendum.md",
}
TITLES = {
    "playbook": "Playbook", "sales-kit": "Sales kit", "delivery-kit": "Delivery kit",
    "reporting-kit": "Reporting kit", "snapshot-template": "Investor Snapshot template",
    "closeout-template": "Close-out report template", "offer-deck": "Offer deck",
    "kickoff-deck": "Kickoff deck", "proposal-template": "Proposal template",
    "engagement-letter-template": "Engagement letter template",
    "onboarding-questionnaire": "Onboarding questionnaire", "extension-addendum": "Extension addendum",
}

# Assets with named placeholders, the sidecar that describes them, and the file name a filled copy gets.
FILLABLE = {
    "proposal-template": ("docs/proposal-template.fields.json", "proposal"),
    "engagement-letter-template": ("docs/engagement-letter-template.fields.json", "engagement-letter"),
    "extension-addendum": ("docs/extension-addendum.fields.json", "extension-addendum"),
    "onboarding-questionnaire": ("docs/onboarding-questionnaire.fields.json", "onboarding-questionnaire"),
    "kickoff-deck": ("decks/kickoff/fields.json", "kickoff-deck"),
    "closeout-template": ("html/closeout-template.fields.json", "closeout-report"),
    "snapshot-template": ("html/snapshot-template.fields.json", "investor-snapshot"),
}
PH = re.compile(r"\{\{\s*([a-z][a-z0-9_]*)\s*(?:\|\s*(upper)\s*)?\}\}")
IF_RE = re.compile(r"<!--if ([a-z][a-z0-9_]*)=(.*?)-->(.*?)<!--/if-->", re.S)
TPL_RE = re.compile(r"<!--tpl-->(.*?)<!--/tpl-->", re.S)
MARKER_LINE = re.compile(r"(?m)^[ \t]*(<!--(?:if [^>]*|/if|tpl|/tpl)-->)[ \t]*\n")
JSON_SCRIPT = re.compile(r'(<script type="application/json"[^>]*>.*?</script>)', re.S)


# Links in the base assets point at the original hosted copies. Rewrite them to the built files.
LINK_MAP = [
    (r"https://claude\.ai/artifact/H86d8Pu3PHhNkKunbxJhwZ", "playbook.html"),
    (r"https://claude\.ai/artifact/PnisicREvcqNnnYG9hhgLh", "sales-kit.html"),
    (r"https://claude\.ai/artifact/L4NVJQX5xLk9RVcFa6vbxR", "delivery-kit.html"),
    (r"https://claude\.ai/artifact/WofGXd8JFwGDjyM9cBPTE7", "reporting-kit.html"),
    (r"https://claude\.ai/artifact/UPHzEwJec3GSzoQbLj4c8J", "snapshot-template.html"),
    (r"https://claude\.ai/artifact/114i9NQmeRnSCtcJoVxDCv", "closeout-template.html"),
    (r"https://claude\.ai/artifact/8MBECr47LdWb8LvF6pXEYD", "decks/offer-deck.html"),
    (r"https://claude\.ai/artifact/BnSxT4ZSzMxiZUAJQC7mqB", "decks/kickoff-deck.html"),
    (r"https://claude\.ai/code/artifact/72323f25-d9a9-4294-bd8d-0fdb332fb598", "docs/onboarding-questionnaire.docx"),
    (r"https://claude\.ai/code/artifact/d72a1fe2-6cd2-4f97-a5d8-6a425bad2967", "docs/extension-addendum.docx"),
    (r"https://claude\.ai/code/artifact/8b6155f0-f674-444a-a51f-c7801e45d10d", "docs/proposal-template.docx"),
    (r"https://docs\.google\.com/document/d/161vnv4P-u6fin3lx8KWjprtIJ61GcGC5Yv2Jxvcz3IY/edit", "docs/proposal-template.docx"),
    (r"https://docs\.google\.com/document/d/1_xpUeNb-aEQNqO9zhVwbi7MHMiO1dOQPWUJcRVTiPPY/edit", "docs/engagement-letter-template.docx"),
]


# ---------------------------------------------------------------- workspace and brand
def ws_paths(workspace):
    root = Path(workspace or os.getcwd()).resolve()
    cfg = root / ".yt-raise"
    return root, cfg, cfg / "overrides", cfg / "brand.json"


def load_brand(brand_file):
    base = json.loads((ASSETS / "brand" / "brand.json").read_text(encoding="utf8"))
    if brand_file.exists():
        over = json.loads(brand_file.read_text(encoding="utf8"))
        for k, v in over.items():
            if k == "colors":
                byrole = {c["role"]: c for c in base["colors"]}
                for c in v:
                    if c.get("role") in byrole:
                        byrole[c["role"]]["value"] = c["value"]
                    elif c.get("base") and c.get("value"):
                        base["colors"].append(c)
            elif k == "fonts":
                for fk, fv in v.items():
                    if isinstance(fv, dict) and fk in base["fonts"]:
                        base["fonts"][fk].update(fv)
                    else:
                        base["fonts"][fk] = fv
            elif k == "logo":
                base["logo"].update(v)
            else:
                base[k] = v
    # Migrate the shipped brand defaults while preserving a practice's custom identity.
    if base.get("name") in {"Yellowtail", "Yellowtail Club", "YT Raise"}:
        base["name"] = "Yellowtail Raise"
    if base.get("practiceName") in {"YT Raise", "Club Raise"}:
        base["practiceName"] = "Yellowtail Raise"
    return base


def brand_transform(text, brand, link_prefix=""):
    # colours: exact hex swap, case-insensitive, only for colours whose value differs
    for c in brand["colors"]:
        if c["base"].lower() != c["value"].lower():
            text = re.sub(re.escape(c["base"]) + r"(?![0-9a-fA-F])", c["value"], text, flags=re.I)
    # fonts
    f = brand["fonts"]
    for key in ("mono", "display", "body"):  # mono first so "Geist Mono" is not caught by "Geist"
        b, v = f[key]["base"], f[key]["value"]
        if b != v:
            text = re.sub(r"(?<![\w-])" + re.escape(b) + r"(?![\w-]| Mono)", v, text)
    base_fonts = json.loads((ASSETS / "brand" / "brand.json").read_text(encoding="utf8"))["fonts"]
    if f.get("googleFontsUrl") and f["googleFontsUrl"] != base_fonts["googleFontsUrl"]:
        text = re.sub(r"https://fonts\.googleapis\.com/css2\?[^\"')]+", f["googleFontsUrl"].replace("\\", "\\\\"), text)
    # names
    if brand.get("name") and brand["name"] != "Yellowtail Raise":
        # brand marks only; "Yellowtail" as the platform name in body copy stays
        text = text.replace("Yellowtail Raise · yellowtail.club", brand["name"] + " · yellowtail.club")
        text = re.sub(r"(<i></i>)Yellowtail Raise(\s*<span>)", r"\g<1>" + brand["name"] + r"\g<2>", text)
        text = re.sub(r">Yellowtail Raise</p>", ">" + brand["name"] + "</p>", text)
    if brand["practiceName"] != "Yellowtail Raise":
        text = text.replace("Yellowtail Raise", brand["practiceName"])
    if brand.get("website") and brand["website"] != "yellowtail.club":
        text = re.sub(r"(?<![\w./@])yellowtail\.club(?![\w/])", brand["website"], text)
    if brand.get("advisorName") and brand["advisorName"] != "Jack":
        text = re.sub(r"\bJack\b", brand["advisorName"], text)
    if brand.get("tagline") and brand["tagline"] != "Stay fresh. Close fast.":
        text = text.replace("Stay fresh. Close fast.", brand["tagline"])
    # links to the original hosted copies -> built files
    for pat, rel in LINK_MAP:
        text = re.sub(pat, link_prefix + rel, text)
    return text


def wrap_page(fragment, title):
    if re.match(r"\s*<!doctype", fragment, re.I):
        return fragment
    return ("<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
            "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">\n"
            + fragment + "\n</html>\n")


def source_for(rel, overrides):
    o = overrides / rel
    return (o if o.exists() else ASSETS / rel), o.exists()


# ---------------------------------------------------------------- placeholders
def norm(v):
    return " ".join(str(v).split()).lower()


def apply_blocks(text, values=None):
    """Template notes and conditional blocks. values=None is the unfilled build: show everything.
    With values, drop <!--tpl--> notes and keep an <!--if key=V--> block only when values[key] is V
    (both kept while the key has no value, so nothing silently disappears)."""
    text = MARKER_LINE.sub(lambda m: m.group(1), text)
    if values is None:
        text = TPL_RE.sub(lambda m: m.group(1), text)
        return IF_RE.sub(lambda m: m.group(3), text)
    text = TPL_RE.sub("", text)

    def cond(m):
        have = values.get(m.group(1))
        if not have or norm(have) == norm(m.group(2)):
            return m.group(3)
        return ""
    return IF_RE.sub(cond, text)


def html_esc(v):
    return html.escape(v, quote=False)


def json_esc(v):
    return json.dumps(v, ensure_ascii=False)[1:-1].replace("</", "<\\/")


def md_esc(v, in_table):
    return " ".join(v.replace("|", "/").split()) if in_table else v


def substitute(text, kind, resolve):
    """Replace every {{key}} with resolve(key), escaped for where it sits: JSON inside a
    <script type="application/json"> block, HTML elsewhere in a page, plain markdown in a doc
    (one line inside a table cell)."""
    def sub(chunk, esc):
        def one(m):
            v = resolve(m.group(1))
            return esc(v.upper() if m.group(2) == "upper" else v)
        return PH.sub(one, chunk)
    if kind == "md":
        return "\n".join(sub(ln, (lambda v, t=ln.lstrip().startswith("|"): md_esc(v, t))) for ln in text.split("\n"))
    parts = JSON_SCRIPT.split(text)
    return "".join(sub(part, json_esc if i % 2 else html_esc) for i, part in enumerate(parts))


def kind_of(rel):
    return "md" if rel.endswith(".md") else "html"


def label_for(key, fields, brand):
    f = fields.get(key) or {}
    lab = f.get("label")
    if lab is None:
        lab = "[" + key.replace("_", " ") + "]"
    return brand_transform(lab, brand) if brand else lab


def load_fields(name, overrides, files=None):
    """The asset's placeholders, in sidecar order, limited to the keys its source (override first)
    actually uses; a key the practice added in an override with no description still appears.
    A practice can describe its own keys in an override copy of the sidecar."""
    if name not in FILLABLE:
        sys.exit(f"'{name}' has no placeholders. Fillable assets: {', '.join(FILLABLE)}")
    rel = FILLABLE[name][0]
    fields = json.loads((ASSETS / rel).read_text(encoding="utf8")).get("fields", {})
    o = overrides / rel
    if o.exists():
        for k, v in json.loads(o.read_text(encoding="utf8")).get("fields", {}).items():
            fields[k] = {**fields.get(k, {}), **v}
    used = []
    for frel in files or find_files(name):
        src, _ = source_for(frel, overrides)
        if src.suffix not in (".md", ".html"):
            continue
        t = src.read_text(encoding="utf8")
        for k in [m.group(1) for m in IF_RE.finditer(t)] + [m.group(1) for m in PH.finditer(t)]:
            if k not in used:
                used.append(k)
    ordered = {k: fields[k] for k in fields if k in used}
    for k in used:
        ordered.setdefault(k, {"description": ""})
    return ordered


def render(text, rel, brand, fields, values=None, link_prefix="", track=None):
    """Brand first (on the template, never on a client's values), then blocks, then placeholders.
    values=None renders the unfilled pack with each key's label."""
    text = brand_transform(text, brand, link_prefix)
    text = apply_blocks(text, values)
    if values is None:
        return substitute(text, kind_of(rel), lambda k: label_for(k, fields, brand))

    def resolve(k):
        v = values.get(k)
        if v:
            track["filled"].add(k); return v
        if (fields.get(k) or {}).get("optional"):
            track["blank"].add(k); return label_for(k, fields, brand)
        track["unfilled"].add(k); return f"[to confirm: {k}]"
    out = substitute(text, kind_of(rel), resolve)
    if kind_of(rel) == "md":
        out = re.sub(r"\n{3,}", "\n\n", out)
    if kind_of(rel) == "html":
        out = re.sub(r'("sample"\s*:\s*)true', r"\1false", out)
    return out


# ---------------------------------------------------------------- decks
VIEWER = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><link rel="stylesheet" href="{fonts}">
<style>
html,body{{margin:0;height:100%;background:#111;font-family:sans-serif}}
#stage{{position:fixed;left:0;right:0;top:0;bottom:44px;overflow:hidden}}
#deck{{position:absolute;left:50%;top:50%;width:1920px;height:1080px;transform-origin:center center}}
{slide_css}
.deck section:not(.on){{display:none!important}}
#bar{{position:fixed;left:0;right:0;bottom:0;display:flex;gap:12px;align-items:center;justify-content:center;padding:8px;background:rgba(0,0,0,.6);color:#eee;font:13px sans-serif}}
#bar button{{font:inherit;background:#333;color:#eee;border:1px solid #555;border-radius:6px;padding:4px 10px;cursor:pointer}}
#notes{{position:fixed;left:16px;right:16px;bottom:48px;max-height:30vh;overflow:auto;background:#fffbe8;color:#222;padding:12px 16px;border-radius:8px;font:15px/1.5 sans-serif;display:none}}
@page{{size:1920px 1080px;margin:0}}@media print{{#bar,#notes{{display:none!important}} #stage{{position:static;display:block}} #deck{{position:static!important;transform:none!important;height:auto}} .deck section{{position:relative!important;display:flex!important;page-break-after:always}}}}
</style></head><body>
<div id="stage"><div class="deck" id="deck">{slides}</div></div>
<div id="notes"></div>
<div id="bar"><button id="prev">&larr;</button><span id="pos"></span><button id="next">&rarr;</button><button id="nb">Notes (N)</button><button onclick="window.print()">Print / PDF</button></div>
<script>
var s=[].slice.call(document.querySelectorAll('#deck section')),i=0,notes=false,n=document.getElementById('notes');
try{{var h=parseInt(location.hash.slice(1));if(h>0&&h<=s.length)i=h-1;}}catch(e){{}}
function fit(){{var k=Math.min(innerWidth/1920,(innerHeight-44)/1080);document.getElementById('deck').style.transform='translate(-50%,-50%) scale('+k+')';}}
function show(){{s.forEach(function(e,j){{e.classList.toggle('on',j===i)}});document.getElementById('pos').textContent=(i+1)+' / '+s.length;var a=s[i].querySelector('aside');n.textContent=a?a.textContent:'';n.style.display=notes&&a?'block':'none';history.replaceState(null,'','#'+(i+1));}}
function go(d){{i=Math.max(0,Math.min(s.length-1,i+d));show();}}
document.getElementById('prev').onclick=function(){{go(-1)}};document.getElementById('next').onclick=function(){{go(1)}};
document.getElementById('nb').onclick=function(){{notes=!notes;show()}};
addEventListener('keydown',function(e){{if(e.key==='ArrowRight'||e.key===' '||e.key==='PageDown')go(1);if(e.key==='ArrowLeft'||e.key==='PageUp')go(-1);if(e.key==='n'||e.key==='N'){{notes=!notes;show()}}}});
addEventListener('resize',fit);fit();show();
</script></body></html>"""


def deck_slides(deck_rel, overrides):
    d_src, _ = source_for(deck_rel + "/deck.json", overrides)
    deck = json.loads(d_src.read_text(encoding="utf8"))
    out = []
    for sid in deck["order"]:
        src, _ = source_for(f"{deck_rel}/slides/{sid}.html", overrides)
        out.append((sid, src.read_text(encoding="utf8")))
    return deck, out


class SlideParser(HTMLParser):
    """Turns one slide <section> into title / eyebrow / body items / tables / notes for PowerPoint."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.bg = None; self.fg = None
        self.stack = []; self.items = []; self.tables = []; self.notes = ""
        self.cur = None; self.skip_depth = None; self.in_aside = False
        self.table = None; self.row = None; self.cell = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs); st = a.get("style", "") or ""
        self.stack.append(tag)
        if tag == "section":
            m = re.search(r"background:\s*(#[0-9a-fA-F]{6})", st); self.bg = m.group(1) if m else None
            m = re.search(r"(?<![-\w])color:\s*(#[0-9a-fA-F]{6})", st); self.fg = m.group(1) if m else None
            return
        if self.skip_depth is None and "position:absolute" in st.replace(" ", ""):
            self.skip_depth = len(self.stack)
        if tag == "aside":
            self.in_aside = True
        if tag == "table":
            self.table = []
        if tag == "tr" and self.table is not None:
            self.row = []
        if tag in ("td", "th") and self.row is not None:
            self.cell = []
        if tag in ("h1", "h2", "h3", "p", "li") and self.skip_depth is None and not self.in_aside and self.cell is None:
            size = re.search(r"font-size:\s*(\d+)px", st)
            mono = "Mono" in st or "Courier" in st
            col = re.search(r"(?<![-\w])color:\s*(#[0-9a-fA-F]{6})", st)
            self.cur = {"tag": tag, "text": "", "size": int(size.group(1)) if size else None,
                        "mono": mono, "italic": "italic" in st, "color": col.group(1) if col else None}
        if tag == "br" and self.cur is not None:
            self.cur["text"] += "\n"

    def handle_endtag(self, tag):
        if self.stack:
            self.stack.pop()
        if self.skip_depth is not None and len(self.stack) < self.skip_depth:
            self.skip_depth = None
        if tag == "aside":
            self.in_aside = False
        if tag in ("td", "th") and self.cell is not None and self.row is not None:
            self.row.append(" ".join("".join(self.cell).split())); self.cell = None
        if tag == "tr" and self.row is not None and self.table is not None:
            self.table.append(self.row); self.row = None
        if tag == "table" and self.table is not None:
            self.tables.append(self.table); self.items.append({"tag": "table", "index": len(self.tables) - 1}); self.table = None
        if self.cur is not None and tag == self.cur["tag"]:
            t = " ".join(self.cur["text"].replace("\n", " \n ").split(" ")).strip()
            t = re.sub(r"[ \t]+", " ", t).replace(" \n ", "\n").strip()
            if t:
                self.cur["text"] = t; self.items.append(self.cur)
            self.cur = None

    def handle_data(self, data):
        if self.in_aside:
            self.notes += data; return
        if self.cell is not None:
            self.cell.append(data); return
        if self.cur is not None:
            self.cur["text"] += data


def hex_rgb(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def luminance(h):
    def ch(c):
        c = c / 255; return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = hex_rgb(h); return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def deck_viewer(title, slides, brand):
    return VIEWER.format(title=html.escape(title), fonts=brand["fonts"]["googleFontsUrl"], slide_css=deck_render.SLIDE_CSS.strip(),
                         slides="\n".join(h for _, h in slides if h.strip()))


def deck_outline(title, slides):
    """A markdown outline of a deck: each slide's text, tables and speaker notes."""
    out = [f"# {title}", ""]
    n = 0
    for sid, raw in slides:
        if not raw.strip():
            continue
        n += 1
        p = SlideParser(); p.feed(raw)
        heads = [it["text"].replace("\n", " ") for it in p.items if it["tag"] in ("h1", "h2")]
        out += [f"## {n}. " + (" ".join(heads) or sid), ""]
        for it in p.items:
            if it["tag"] == "table":
                rows = [r for r in p.tables[it["index"]] if any(c.strip() for c in r)]
                for ri, r in enumerate(rows):
                    out.append("| " + " | ".join(c.replace("|", "/") for c in r) + " |")
                    if ri == 0:
                        out.append("|" + " --- |" * len(r))
                out.append("")
            elif it["tag"] not in ("h1", "h2"):
                out.append(("- " if it["tag"] == "li" else "") + it["text"].replace("\n", " "))
        if p.notes.strip():
            out += ["", "*Notes: " + " ".join(p.notes.split()) + "*"]
        out.append("")
    return "\n".join(out)


PPTX_MODES = ("design", "image", "text")


def build_pptx(title, slides_html, brand, out_file, mode="design", fonts="brand"):
    """The deck as a .pptx. design: native shapes and text where the browser put them (deck_render.py);
    image: each slide a picture; text: the text-only fallback. design and image need a Chromium; without
    one, design falls back to text and says so. Returns {mode, issues, warnings}, or None when python-pptx
    is missing."""
    try:
        import pptx  # noqa: F401
    except ImportError:
        print("  ! python-pptx not installed: skipping", out_file.name, "(pip install python-pptx)", file=sys.stderr)
        return None
    slides = [h for _, h in slides_html if h.strip()]
    notes = []
    for h in slides:
        p = SlideParser(); p.feed(h); notes.append(" ".join(p.notes.split()))
    result = {"mode": mode, "issues": [], "warnings": []}
    if mode in ("design", "image"):
        browser = deck_render.find_browser()
        if not browser:
            result["warnings"].append("no Chrome, Chromium or Edge found (set YT_RAISE_CHROME): wrote the text-only layout")
            mode = result["mode"] = "text"
    try:
        if mode == "design":
            geometry = deck_render.layout(browser, slides, brand["fonts"]["googleFontsUrl"])
            for n, g in enumerate(geometry, 1):
                result["issues"] += [{"slide": n, "id": g.get("id"), **i} for i in g["issues"]]
            result["warnings"] += deck_render.write_design(geometry, notes, brand, out_file, fonts)
        elif mode == "image":
            import tempfile
            with tempfile.TemporaryDirectory(prefix="raise-slides-") as tmp:
                pngs = deck_render.screenshots(browser, slides, brand["fonts"]["googleFontsUrl"], tmp)
                deck_render.write_images(pngs, notes, brand, out_file)
    except (RuntimeError, OSError, ValueError, subprocess.SubprocessError) as e:
        result["warnings"].append(f"{mode} mode failed ({e}): wrote the text-only layout")
        mode = result["mode"] = "text"
    if mode == "text":
        build_pptx_text(title, slides_html, brand, out_file)
    for w in result["warnings"]:
        print("  !", out_file.name + ":", w, file=sys.stderr)
    for i in result["issues"]:
        print(f"  ! {out_file.name} slide {i['slide']} ({i['id']}): {i['kind']}: {i['text']}", file=sys.stderr)
    return result


def build_pptx_text(title, slides_html, brand, out_file):
    """The text-only layout: each slide's eyebrow, headings, tables and body stacked on a blank slide."""
    try:
        from pptx import Presentation
        from pptx.util import Inches, Pt, Emu
        from pptx.dml.color import RGBColor
        from pptx.enum.text import MSO_AUTO_SIZE
    except ImportError:
        print("  ! python-pptx not installed: skipping", out_file.name, "(pip install python-pptx)", file=sys.stderr)
        return False
    prs = Presentation(); prs.slide_width = Inches(13.333); prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]
    body_font = brand["fonts"]["body"]["value"]; mono_font = brand["fonts"]["mono"]["value"]; disp_font = brand["fonts"]["display"]["value"]
    colors = {c["role"]: c["value"] for c in brand["colors"]}
    for sid, raw in slides_html:
        if not raw.strip():
            continue
        p = SlideParser(); p.feed(raw)
        s = prs.slides.add_slide(blank)
        bg = p.bg or colors["paper"]
        s.background.fill.solid(); s.background.fill.fore_color.rgb = RGBColor(*hex_rgb(bg))
        dark = luminance(bg) < 0.4
        default_fg = p.fg or ("#F4F2EC" if dark else colors["ink"])
        items = p.items
        heads = [it for it in items if it["tag"] in ("h1", "h2")]
        eyebrow = next((it for it in items if it["tag"] == "p" and it["mono"]), None)
        y = Inches(0.6)
        if eyebrow and items.index(eyebrow) < (items.index(heads[0]) if heads else 99):
            tb = s.shapes.add_textbox(Inches(0.7), y, Inches(11.9), Inches(0.4)); tf = tb.text_frame
            r = tf.paragraphs[0].add_run(); r.text = eyebrow["text"].upper(); r.font.size = Pt(12); r.font.name = mono_font
            r.font.color.rgb = RGBColor(*hex_rgb(eyebrow["color"] or colors["accentInk"])); y += Inches(0.45)
            items = [it for it in items if it is not eyebrow]
        if heads:
            tb = s.shapes.add_textbox(Inches(0.7), y, Inches(11.9), Inches(1.5)); tf = tb.text_frame; tf.word_wrap = True
            for k, h in enumerate(heads):
                para = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
                r = para.add_run(); r.text = h["text"]
                r.font.size = Pt(40 if h["tag"] == "h1" else 30); r.font.bold = not h["italic"]; r.font.italic = h["italic"]
                r.font.name = disp_font if h["italic"] else body_font
                r.font.color.rgb = RGBColor(*hex_rgb(h["color"] or default_fg))
            y += Inches(0.6 * len(heads) + 0.5)
            items = [it for it in items if it not in heads]
        body = [it for it in items if it["tag"] != "table"]
        tables = [p.tables[it["index"]] for it in items if it["tag"] == "table"]
        if tables:
            for t in tables:
                rows = [r for r in t if any(c.strip() for c in r)]
                if not rows:
                    continue
                cols = max(len(r) for r in rows)
                h = Inches(min(4.8, 0.42 * len(rows)))
                shp = s.shapes.add_table(len(rows), cols, Inches(0.7), y, Inches(11.9), h).table
                for ri, r in enumerate(rows):
                    for ci in range(cols):
                        cell = shp.cell(ri, ci); cell.text = r[ci] if ci < len(r) else ""
                        for para in cell.text_frame.paragraphs:
                            for run in para.runs:
                                run.font.size = Pt(12); run.font.name = body_font; run.font.bold = ri == 0
                y += h + Inches(0.2)
        if body:
            tb = s.shapes.add_textbox(Inches(0.7), y, Inches(11.9), Inches(7.5) - y - Inches(0.5)); tf = tb.text_frame
            tf.word_wrap = True; tf.auto_size = MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE
            first = True
            for it in body:
                para = tf.paragraphs[0] if first else tf.add_paragraph(); first = False
                r = para.add_run(); r.text = ("• " if it["tag"] == "li" else "") + it["text"]
                big = (it["size"] or 28) >= 90
                r.font.size = Pt(28 if big else (16 if it["tag"] == "h3" else 13))
                r.font.bold = it["tag"] == "h3"; r.font.italic = it["italic"]
                r.font.name = mono_font if it["mono"] else (disp_font if it["italic"] else body_font)
                r.font.color.rgb = RGBColor(*hex_rgb(it["color"] or default_fg))
                para.space_after = Pt(4)
        if p.notes.strip():
            s.notes_slide.notes_text_frame.text = " ".join(p.notes.split())
    prs.save(out_file); return True


# ---------------------------------------------------------------- docs
DOC_GREY = "#6E6B62"   # warm grey for running heads, captions and quotes (a neutral, see brand.json)
DOC_RULE = "#E4E1D7"   # table and section rules


def md_inline(par, text, font, color=None, bold_all=False, link_color=None):
    from docx.shared import RGBColor as DRGB
    parts = re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`|\[[^\]]+\]\([^)\s]+\))", text)
    for part in parts:
        if not part:
            continue
        link = re.fullmatch(r"\[([^\]]+)\]\(([^)\s]+)\)", part)
        b = part.startswith("**"); i = part.startswith("*") and not b; c = part.startswith("`")
        t = link.group(1) if link else (part.strip("*`") if (b or i or c) else part)
        r = par.add_run(t); r.bold = b or bold_all or None; r.italic = i or None
        if font:
            r.font.name = font
        if link and link_color:
            r.font.underline = True; r.font.color.rgb = DRGB(*hex_rgb(link_color))
        elif color:
            r.font.color.rgb = DRGB(*hex_rgb(color))


def _set_fonts(style_or_run_font_el, family):
    """Name the family for every script, so Word does not mix in its theme font for some characters."""
    from docx.oxml.ns import qn
    rpr = style_or_run_font_el
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = rpr.makeelement(qn("w:rFonts"), {}); rpr.insert(0, rf)
    for k in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rf.set(qn(k), family)
    for k in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"):
        rf.attrib.pop(qn(k), None)


def _border(el, tag, side, size_eighths, color, space=1):
    """A paragraph (w:pBdr) or table (w:tblBorders) border side; size in eighths of a point."""
    from docx.oxml.ns import qn
    box = el.find(qn(tag))
    if box is None:
        box = el.makeelement(qn(tag), {}); el.append(box)
    b = box.makeelement(qn("w:" + side), {qn("w:val"): "single" if size_eighths else "nil", qn("w:sz"): str(size_eighths),
                                          qn("w:space"): str(space), qn("w:color"): color.lstrip("#")})
    old = box.find(qn("w:" + side))
    if old is not None:
        box.remove(old)
    order = ["top", "left", "start", "bottom", "right", "end", "insideH", "insideV"]
    nxt = next((box.find(qn("w:" + o)) for o in order[order.index(side) + 1:] if box.find(qn("w:" + o)) is not None), None)
    if nxt is not None:
        nxt.addprevious(b)
    else:
        box.append(b)


def _field(par, code, font, size, color):
    """A Word field (PAGE, NUMPAGES) as a run."""
    from docx.oxml.ns import qn
    from docx.shared import Pt, RGBColor as DRGB
    for kind, text in (("begin", None), (None, code), ("separate", None), (None, "1"), ("end", None)):
        r = par.add_run(); r.font.name = font; r.font.size = Pt(size); r.font.color.rgb = DRGB(*hex_rgb(color))
        if kind:
            fc = r._r.makeelement(qn("w:fldChar"), {qn("w:fldCharType"): kind}); r._r.append(fc)
        elif text == code:
            it = r._r.makeelement(qn("w:instrText"), {qn("xml:space"): "preserve"}); it.text = f" {code} "; r._r.append(it)
        else:
            r.text = text


def docx_template(brand):
    """A Document in the practice's brand: the reference template every .docx is written on. Built from
    brand.json each time, so /yt-raise:brand-update restyles the documents the way it does the HTML.
    Page A4; Normal, headings, lists and quotes in the brand's fonts and ink; the fonts' fallbacks
    (fonts.<role>.fallback) in the font table, which is what Word substitutes on a machine without them;
    a running head with the practice's mark and website, and page X of Y at the foot."""
    import docx
    from docx.shared import Pt, Mm, RGBColor as DRGB
    from docx.enum.text import WD_TAB_ALIGNMENT, WD_ALIGN_PARAGRAPH
    d = docx.Document()
    f = brand["fonts"]; body, disp, mono = f["body"]["value"], f["display"]["value"], f["mono"]["value"]
    ink, acc = brand_colour(brand, "ink"), brand_colour(brand, "accent")
    acc_ink = brand_colour(brand, "accentInk")
    sec = d.sections[0]
    sec.page_width, sec.page_height = Mm(210), Mm(297)
    sec.left_margin = sec.right_margin = Mm(22); sec.top_margin = Mm(24); sec.bottom_margin = Mm(22)
    sec.header_distance = sec.footer_distance = Mm(10)
    st = d.styles["Normal"]; st.font.size = Pt(10.5); st.font.color.rgb = DRGB(*hex_rgb(ink))
    _set_fonts(st.element.get_or_add_rPr(), body)
    st.paragraph_format.space_after = Pt(6); st.paragraph_format.line_spacing = 1.2
    for lvl, (fam, size, italic, before) in {1: (disp, 24, True, 0), 2: (body, 15, False, 18), 3: (body, 12, False, 12)}.items():
        hs = d.styles[f"Heading {lvl}"]
        hs.font.size = Pt(size); hs.font.bold = not italic; hs.font.italic = italic; hs.font.color.rgb = DRGB(*hex_rgb(ink))
        _set_fonts(hs.element.get_or_add_rPr(), fam)
        hs.paragraph_format.space_before = Pt(before); hs.paragraph_format.space_after = Pt(8 if lvl == 1 else 4)
        hs.paragraph_format.keep_with_next = True
        if lvl == 1:
            _border(hs.element.get_or_add_pPr(), "w:pBdr", "bottom", 18, acc, 6)
    for name in ("List Bullet", "List Number"):
        d.styles[name].paragraph_format.space_after = Pt(3)
    q = d.styles["Quote"] if "Quote" in [s.name for s in d.styles] else d.styles.add_style("Quote", 1)
    q.font.italic = True; q.font.color.rgb = DRGB(*hex_rgb(DOC_GREY)); q.paragraph_format.left_indent = Mm(4)
    _border(q.element.get_or_add_pPr(), "w:pBdr", "left", 18, acc, 8)
    # running head: the practice's mark and name, the website on the right; page X of Y at the foot
    width = sec.page_width - sec.left_margin - sec.right_margin
    d.styles["Header"].paragraph_format.tab_stops.clear_all()   # Word's default centre stop would catch the tab
    hp = sec.header.paragraphs[0]; hp.paragraph_format.tab_stops.add_tab_stop(width, WD_TAB_ALIGNMENT.RIGHT)
    r = hp.add_run("■ "); r.font.color.rgb = DRGB(*hex_rgb(acc)); r.font.size = Pt(9); r.font.name = body
    r = hp.add_run(brand["practiceName"]); r.bold = True; r.font.size = Pt(8.5); r.font.name = body
    r = hp.add_run("\t" + (brand.get("website") or "")); r.font.size = Pt(8.5); r.font.name = mono
    r.font.color.rgb = DRGB(*hex_rgb(DOC_GREY))
    _border(hp._p.get_or_add_pPr(), "w:pBdr", "bottom", 4, DOC_RULE, 4)
    fp = sec.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r = fp.add_run("Page "); r.font.size = Pt(8.5); r.font.name = mono; r.font.color.rgb = DRGB(*hex_rgb(DOC_GREY))
    _field(fp, "PAGE", mono, 8.5, DOC_GREY)
    r = fp.add_run(" of "); r.font.size = Pt(8.5); r.font.name = mono; r.font.color.rgb = DRGB(*hex_rgb(DOC_GREY))
    _field(fp, "NUMPAGES", mono, 8.5, DOC_GREY)
    # what Word substitutes when a brand font is missing
    defaults = {"body": ("Arial", "swiss", "variable"), "display": ("Georgia", "roman", "variable"),
                "mono": ("Courier New", "modern", "fixed")}
    for part in d.part.package.parts:
        if str(part.partname) == "/word/fontTable.xml":
            xml = part.blob.decode("utf8")
            add = ""
            for role, (alt, fam, pitch) in defaults.items():
                name = f[role]["value"]; alt = f[role].get("fallback") or alt
                if f'w:name="{name}"' not in xml:
                    add += (f'<w:font w:name="{html.escape(name)}"><w:altName w:val="{html.escape(alt)}"/>'
                            f'<w:family w:val="{fam}"/><w:pitch w:val="{pitch}"/></w:font>')
            part._blob = xml.replace("</w:fonts>", add + "</w:fonts>").encode("utf8")
    d.core_properties.author = brand.get("advisorName") or brand["practiceName"]
    d.core_properties.company = brand["practiceName"] if hasattr(d.core_properties, "company") else None
    d._yt = {"body": body, "ink": ink, "accent": acc, "accentInk": acc_ink}
    return d


def docx_table(d, rows, body_font, ink):
    """A table in the house style: bold header over an ink rule, light rules between rows, no grid."""
    from docx.shared import Pt
    from docx.oxml.ns import qn
    cols = max(len(r) for r in rows)
    t = d.add_table(rows=len(rows), cols=cols)
    tblPr = t._tbl.tblPr
    for side in ("top", "left", "bottom", "right", "insideV"):
        _border(tblPr, "w:tblBorders", side, 0, DOC_RULE)
    _border(tblPr, "w:tblBorders", "insideH", 4, DOC_RULE)
    _border(tblPr, "w:tblBorders", "bottom", 4, DOC_RULE)
    for ri, r in enumerate(rows):
        for ci in range(cols):
            cell = t.cell(ri, ci); cell.text = ""
            par = cell.paragraphs[0]; par.paragraph_format.space_after = Pt(2)
            md_inline(par, r[ci] if ci < len(r) else "", None, bold_all=(ri == 0), link_color=d._yt["accentInk"])
            if ri == 0:
                tcPr = cell._tc.get_or_add_tcPr()
                _border(tcPr, "w:tcBorders", "bottom", 12, ink)
    if rows:
        trPr = t.rows[0]._tr.get_or_add_trPr()
        trPr.append(trPr.makeelement(qn("w:tblHeader"), {}))
    return t


def build_docx(md_text, brand, out_file):
    try:
        import docx  # noqa: F401
    except ImportError:
        print("  ! python-docx not installed: skipping", out_file.name, "(pip install python-docx)", file=sys.stderr)
        return False
    d = docx_template(brand)
    ink, link = d._yt["ink"], d._yt["accentInk"]
    lines = md_text.splitlines(); i = 0
    while i < len(lines):
        ln = lines[i]; s = ln.strip()
        if not s or re.fullmatch(r"<!--.*?-->", s):
            i += 1; continue
        if re.fullmatch(r"-{3,}|\*{3,}|_{3,}", s):
            _border(d.add_paragraph()._p.get_or_add_pPr(), "w:pBdr", "bottom", 4, DOC_RULE); i += 1; continue
        m = re.match(r"(#{1,6})\s+(.*)", s)
        if m:
            h = d.add_heading(level=min(len(m.group(1)), 3)); md_inline(h, m.group(2), None, link_color=link); i += 1; continue
        if s.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
                    rows.append(cells)
                i += 1
            if rows:
                docx_table(d, rows, None, ink); d.add_paragraph()
            continue
        if s.startswith(">"):
            q = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                q.append(lines[i].strip()[1:].strip()); i += 1
            md_inline(d.add_paragraph(style="Quote"), " ".join(q), None, link_color=link); continue
        m = re.match(r"\s*[-*]\s+(.*)", ln)
        if m:
            md_inline(d.add_paragraph(style="List Bullet"), m.group(1), None, link_color=link); i += 1; continue
        m = re.match(r"\s*\d+\.\s+(.*)", ln)
        if m:
            md_inline(d.add_paragraph(style="List Number"), m.group(1), None, link_color=link); i += 1; continue
        md_inline(d.add_paragraph(), s, None, link_color=link); i += 1
    d.save(out_file); return True


# ---------------------------------------------------------------- index page
def brand_colour(brand, role):
    return next(c["value"] for c in brand["colors"] if c["role"] == role)


def index_page(brand, built, footer=None):
    acc, ink, paper = brand_colour(brand, "accent"), brand_colour(brand, "ink"), brand_colour(brand, "paper")
    rows = "".join(f'<li><a href="{html.escape(p)}">{html.escape(t)}</a> <span>{html.escape(k)}</span></li>' for t, p, k in built)
    footer = footer or "Rebuild after any change: <code>/yt-raise:playbook</code>. Editable files: decks (.pptx) and documents (.docx) in their folders."
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(brand['practiceName'])} · Assets</title><link rel="stylesheet" href="{brand['fonts']['googleFontsUrl']}">
<style>body{{margin:0;background:{paper};color:{ink};font-family:'{brand['fonts']['body']['value']}',Arial,sans-serif}}main{{max-width:760px;margin:0 auto;padding:48px 16px}}
h1{{font-size:34px;margin:0 0 8px}}h1 i{{display:inline-block;width:18px;height:18px;border-radius:5px;background:{acc};margin-right:10px}}
p{{color:#5E5B53}}ul{{list-style:none;padding:0;margin:24px 0}}li{{padding:12px 0;border-top:1px solid #E4E1D7;display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap}}
a{{color:inherit;font-weight:600}}span{{font-size:13px;color:#5E5B53}}</style></head><body><main>
<h1><i></i>{html.escape(brand['practiceName'])}</h1><p>Playbook and assets, built in your brand. Start with the playbook.</p>
<ul>{rows}</ul><p>{footer}</p></main></body></html>"""


# ---------------------------------------------------------------- documents as a web page
def md_inline_html(text):
    t = html.escape(text, quote=False)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", t)
    return re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", lambda m: f'<a href="{html.escape(m.group(2))}">{m.group(1)}</a>', t)


def md_page(md_text, title, brand):
    """A document's markdown as one readable page in the brand: the web copy of a .docx, for an artifact."""
    out, lines, i = [], md_text.split("\n"), 0
    while i < len(lines):
        ln = lines[i]
        s = ln.strip()
        if not s or re.fullmatch(r"<!--.*?-->", s):
            i += 1; continue
        if re.fullmatch(r"-{3,}|\*{3,}", s):
            out.append("<hr>"); i += 1; continue
        m = re.match(r"(#{1,6})\s+(.*)", s)
        if m:
            n = len(m.group(1)); out.append(f"<h{n}>{md_inline_html(m.group(2))}</h{n}>"); i += 1; continue
        if s.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
                    rows.append(cells)
                i += 1
            head, body = rows[0], rows[1:]
            th = "".join(f"<th>{md_inline_html(c)}</th>" for c in head)
            tr = "".join("<tr>" + "".join(f"<td>{md_inline_html(c)}</td>" for c in r) + "</tr>" for r in body)
            out.append(f'<div class="t"><table><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'); continue
        lm = re.match(r"(\s*)([-*]|\d+\.)\s+(.*)", ln)
        if lm:
            tag = "ol" if lm.group(2)[0].isdigit() else "ul"
            items = []
            while i < len(lines):
                m2 = re.match(r"\s*([-*]|\d+\.)\s+(.*)", lines[i])
                if not m2 or (m2.group(1)[0].isdigit()) != (tag == "ol"):
                    break
                items.append(f"<li>{md_inline_html(m2.group(2))}</li>"); i += 1
            out.append(f"<{tag}>{''.join(items)}</{tag}>"); continue
        if s.startswith(">"):
            q = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                q.append(lines[i].strip()[1:].strip()); i += 1
            out.append(f"<blockquote>{md_inline_html(' '.join(q))}</blockquote>"); continue
        para = []
        while i < len(lines) and lines[i].strip() and not re.match(r"\s*(#{1,6}\s|\||[-*]\s|\d+\.\s|>|-{3,})", lines[i]):
            para.append(lines[i].strip()); i += 1
        out.append(f"<p>{md_inline_html(' '.join(para))}</p>")
    acc, ink, paper = brand_colour(brand, "accent"), brand_colour(brand, "ink"), brand_colour(brand, "paper")
    f = brand["fonts"]
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title><link rel="stylesheet" href="{f['googleFontsUrl']}">
<style>body{{margin:0;background:{paper};color:{ink};font-family:'{f['body']['value']}',Arial,sans-serif;line-height:1.55}}
main{{max-width:820px;margin:0 auto;padding:48px 16px 80px}}h1,h2,h3{{font-family:'{f['display']['value']}',Georgia,serif;line-height:1.2}}
h1{{font-size:34px;margin:0 0 24px;padding-bottom:16px;border-bottom:3px solid {acc}}}h2{{font-size:24px;margin:40px 0 12px}}h3{{font-size:18px;margin:28px 0 8px}}
a{{color:{acc}}}code{{font-family:'{f['mono']['value']}',monospace;font-size:.9em}}hr{{border:0;border-top:1px solid #E4E1D7;margin:32px 0}}
.t{{overflow-x:auto;margin:16px 0}}table{{border-collapse:collapse;width:100%;font-size:15px}}th,td{{text-align:left;vertical-align:top;padding:8px 10px;border-bottom:1px solid #E4E1D7}}
th{{font-weight:600;border-bottom:2px solid {ink}}}blockquote{{margin:16px 0;padding:8px 16px;border-left:3px solid {acc};color:#5E5B53}}
@media print{{main{{padding:0}}}}</style></head><body><main>
{chr(10).join(out)}
</main></body></html>"""


# ---------------------------------------------------------------- artifact publishing
# In claude.ai each asset is its own private artifact, titled "<practice> – <Asset>" (a client's copy
# "<client> – <Asset>"), and the practice folder's assets.csv records each one's URL (references/assets.md,
# "The asset registry"). The script never sees the registry: the skill passes the
# known URLs in with --urls, and links between assets point at them. A link to an asset with no URL yet
# stays relative and the page is listed under secondPass, to republish once everything has a URL;
# `check-links` refuses to let a page with such a link (or another person's artifact) be published.
# Decks and documents carry their outline / markdown as `source`, for the Slides and Docs artifact types;
# `page` is the HTML to publish when the session has no such type. Office files go to the person as files.
ARTIFACT_NAMES = {
    "playbook": "Playbook", "sales-kit": "Sales Kit", "delivery-kit": "Delivery Kit",
    "reporting-kit": "Reporting Kit", "snapshot-template": "Snapshot Template",
    "closeout-template": "Close-out Template", "offer-deck": "Offer Deck", "kickoff-deck": "Kickoff Deck",
    "proposal-template": "Proposal Template", "engagement-letter-template": "Engagement Letter Template",
    "onboarding-questionnaire": "Onboarding Questionnaire", "extension-addendum": "Extension Addendum",
    "asset-index": "Asset Index",
}
CLIENT_TITLES = {"kickoff-deck": "Kickoff Deck", "closeout-template": "Close-out Report",
                 "snapshot-template": "Investor Snapshot", "proposal-template": "Proposal",
                 "engagement-letter-template": "Engagement Letter", "extension-addendum": "Extension Addendum",
                 "onboarding-questionnaire": "Onboarding Questionnaire"}
DEFAULT_PRACTICE = "Yellowtail Raise"
ASSET_LINK = re.compile(r'(href=")(?:\.\./)*(?:(?:decks|docs)/)?([a-z0-9-]+)\.(?:html|pptx|docx|md)(#[^"]*)?(")')


def artifact_kind(name):
    return "slides" if name in DECKS else "docs" if name in DOCS else "html"


def practice_label(brand_file):
    """The practice name for artifact titles: the practice's own brand.json, else "Yellowtail Raise"."""
    try:
        label = json.loads(brand_file.read_text(encoding="utf8")).get("practiceName") or DEFAULT_PRACTICE
        return DEFAULT_PRACTICE if label in {"YT Raise", "Club Raise"} else label
    except (OSError, ValueError, AttributeError):
        return DEFAULT_PRACTICE


def load_urls(path):
    if not path or not Path(path).exists():
        return {}  # nothing published yet: links stay local
    try:
        raw = json.loads(Path(path).read_text(encoding="utf8"))
    except (OSError, ValueError) as e:
        sys.exit(f"Could not read the URLs file {path}: {e}")
    if not isinstance(raw, dict):
        sys.exit("The URLs file must be one JSON object of asset name -> artifact URL.")
    return {k: v for k, v in raw.items() if isinstance(v, str) and v.startswith("https://")}


def link_assets(text, urls):
    """Point links between assets at their artifacts. Returns the text, the assets it links to and
    those still without a URL."""
    linked, unresolved = set(), set()

    def sub(m):
        name = m.group(2)
        if name not in ARTIFACT_NAMES:
            return m.group(0)
        linked.add(name)
        if urls.get(name):
            return m.group(1) + html.escape(urls[name]) + (m.group(3) or "") + m.group(4)
        unresolved.add(name)
        return m.group(0)
    return ASSET_LINK.sub(sub, text), linked, unresolved


def stage_assets(out, brand, brand_file, built, urls, overrides, with_index):
    """One entry per asset in <out>/publish.json, each with its own web page in <out>/_artifact/."""
    stage = out / "_artifact"
    stage.mkdir(exist_ok=True)
    practice = practice_label(brand_file)
    entries = []
    for name, files in built.items():
        kind = artifact_kind(name)
        if kind == "html":
            page_text, source = (out / f"{name}.html").read_text(encoding="utf8"), None
        elif kind == "slides":
            page_text, source = (out / "decks" / f"{name}.html").read_text(encoding="utf8"), out / "decks" / f"{name}.md"
        else:
            source = out / "docs" / f"{name}.md"
            page_text = md_page(source.read_text(encoding="utf8"), f"{practice} – {ARTIFACT_NAMES[name]}", brand)
        page_text, linked, unresolved = link_assets(page_text, urls)
        page = stage / f"{name}.html"
        page.write_text(page_text, encoding="utf8")
        entries.append({
            "asset": name, "title": f"{practice} – {ARTIFACT_NAMES[name]}", "type": kind,
            "url": urls.get(name), "page": str(page), "source": str(source) if source else None,
            "deliver": [str(f) for f in files if f.suffix in (".docx", ".pptx")],
            "override": any((overrides / f).exists() for f in find_files(name)),
            "linksTo": sorted(linked), "unresolved": sorted(unresolved),
        })
    if with_index:
        # The index lists every asset, by URL where one is known.
        rows = [(ARTIFACT_NAMES[n], urls.get(n) or f"{n}.html", {"html": "Page", "slides": "Deck", "docs": "Document"}[artifact_kind(n)])
                for n in ARTIFACT_NAMES if n != "asset-index"]
        unresolved = sorted(n for n in ARTIFACT_NAMES if n != "asset-index" and not urls.get(n))
        page = stage / "asset-index.html"
        page.write_text(index_page(brand, rows, "Rebuilt and republished by <code>/yt-raise:playbook update</code>. "
                                   "Editable decks and documents: <code>/yt-raise:export-assets</code>."), encoding="utf8")
        entries.append({"asset": "asset-index", "title": f"{practice} – Asset Index", "type": "html",
                        "url": urls.get("asset-index"), "page": str(page), "source": None, "deliver": [],
                        "override": False, "linksTo": [n for n in ARTIFACT_NAMES if n != "asset-index"],
                        "unresolved": unresolved})
    m = {"practice": practice, "assets": entries,
         "secondPass": [e["asset"] for e in entries if e["unresolved"]]}
    (out / "publish.json").write_text(json.dumps(m, indent=2, ensure_ascii=False), encoding="utf8")
    print("Publish manifest", out / "publish.json")


# ---------------------------------------------------------------- commands
def cmd_build(a):
    root, cfg, overrides, brand_file = ws_paths(a.workspace)
    brand = load_brand(brand_file)
    out = Path(a.out).resolve() if a.out else root / "yt-raise-assets"
    formats = set((a.formats or "html,pptx,docx").split(","))
    only = set(a.only.split(",")) if a.only else None
    (out / "decks").mkdir(parents=True, exist_ok=True); (out / "docs").mkdir(parents=True, exist_ok=True)
    built, files = [], {}
    for name, rel in HTML_ASSETS.items():
        if only and name not in only:
            continue
        src, ov = source_for(rel, overrides)
        fields = load_fields(name, overrides) if name in FILLABLE else {}
        page = wrap_page(render(src.read_text(encoding="utf8"), rel, brand, fields), TITLES[name])
        (out / f"{name}.html").write_text(page, encoding="utf8")
        files[name] = [out / f"{name}.html"]
        built.append((TITLES[name], f"{name}.html", "HTML" + (" · customised" if ov else "")))
        print("  ✓", f"{name}.html", "(override)" if ov else "")
    for name, rel in DECKS.items():
        if only and name not in only:
            continue
        deck, slides = deck_slides(rel, overrides)
        fields = load_fields(name, overrides) if name in FILLABLE else {}
        slides = [(sid, render(h, ".html", brand, fields, link_prefix="../")) for sid, h in slides]
        title = brand_transform(deck.get("title", TITLES[name]), brand)
        files[name] = []
        if "html" in formats:
            (out / "decks" / f"{name}.html").write_text(deck_viewer(title, slides, brand), encoding="utf8")
            (out / "decks" / f"{name}.md").write_text(deck_outline(title, slides), encoding="utf8")
            files[name] += [out / "decks" / f"{name}.html", out / "decks" / f"{name}.md"]
            built.append((TITLES[name], f"decks/{name}.html", "Presentable deck (arrow keys, N for notes)"))
            print("  ✓", f"decks/{name}.html")
        res = build_pptx(title, slides, brand, out / "decks" / f"{name}.pptx", a.pptx_mode, a.pptx_fonts) \
            if "pptx" in formats else None
        if res:
            files[name].append(out / "decks" / f"{name}.pptx")
            built.append((TITLES[name] + " (editable)", f"decks/{name}.pptx", "PowerPoint / Google Slides"))
            print("  ✓", f"decks/{name}.pptx", f"({res['mode']} mode)")
    for name, rel in DOCS.items():
        if only and name not in only:
            continue
        src, ov = source_for(rel, overrides)
        fields = load_fields(name, overrides) if name in FILLABLE else {}
        md = render(src.read_text(encoding="utf8"), rel, brand, fields)
        (out / "docs" / f"{name}.md").write_text(md, encoding="utf8")
        files[name] = [out / "docs" / f"{name}.md"]
        if "docx" in formats and build_docx(md, brand, out / "docs" / f"{name}.docx"):
            files[name].append(out / "docs" / f"{name}.docx")
            built.append((TITLES[name], f"docs/{name}.docx", "Word / Google Docs" + (" · customised" if ov else "")))
            print("  ✓", f"docs/{name}.docx")
        else:
            built.append((TITLES[name], f"docs/{name}.md", "Markdown"))
    if not only:
        (out / "index.html").write_text(index_page(brand, built), encoding="utf8")
    print("Built into", out)
    if a.publish_manifest:
        if "html" not in formats:
            sys.exit("--publish-manifest needs the html format: an artifact is a web page.")
        stage_assets(out, brand, brand_file, files, load_urls(a.urls), overrides, not only or "asset-index" in only)


def cmd_fields(a):
    root, cfg, overrides, _ = ws_paths(a.workspace)
    out = []
    for k, f in load_fields(a.name, overrides).items():
        row = {"key": k, "description": f.get("description", "")}
        if f.get("optional"):
            row["optional"] = True
        out.append(row)
    print(json.dumps(out, indent=2, ensure_ascii=False))


def slugify(v):
    s = re.sub(r"[^a-z0-9]+", "-", str(v).lower()).strip("-")
    return s or "client"


def cmd_fill(a):
    root, cfg, overrides, brand_file = ws_paths(a.workspace)
    brand = load_brand(brand_file)
    if a.name not in FILLABLE:
        sys.exit(f"'{a.name}' has no placeholders. Fillable assets: {', '.join(FILLABLE)}")
    try:
        raw = json.loads(Path(a.values).read_text(encoding="utf8"))
    except (OSError, ValueError) as e:
        sys.exit(f"Could not read the values file {a.values}: {e}")
    if not isinstance(raw, dict):
        sys.exit("The values file must be one JSON object of key -> string.")
    values = {k: ("" if v is None else str(v)).strip() for k, v in raw.items() if not isinstance(v, (dict, list))}
    slug = slugify(values.get("client_name") or values.get("client") or values.get("client_legal_name") or "client")
    default_out = root / "yt-raise-assets" / "clients" / slug
    out = Path(a.out).resolve() if a.out else default_out
    out.mkdir(parents=True, exist_ok=True)
    prefix = "../../" if out == default_out else ""
    formats = set((a.formats or "html,md,pptx,docx").split(","))
    fields = load_fields(a.name, overrides)
    stem = FILLABLE[a.name][1]
    track = {"filled": set(), "blank": set(), "unfilled": set()}
    pptx_result = None
    written, skipped = [], []
    urls = load_urls(a.urls)
    if a.name in DOCS:
        rel = DOCS[a.name]
        src, ov = source_for(rel, overrides)
        md = render(src.read_text(encoding="utf8"), rel, brand, fields, values, prefix, track)
        (out / f"{stem}.md").write_text(md, encoding="utf8"); written.append(out / f"{stem}.md")
        if "docx" in formats:
            if build_docx(md, brand, out / f"{stem}.docx"):
                written.append(out / f"{stem}.docx")
            else:
                skipped.append(f"{stem}.docx: python-docx is not installed (pip install python-docx)")
    elif a.name in HTML_ASSETS:
        rel = HTML_ASSETS[a.name]
        src, ov = source_for(rel, overrides)
        page = wrap_page(render(src.read_text(encoding="utf8"), rel, brand, fields, values, prefix, track), TITLES[a.name])
        if a.publish_manifest:
            page = link_assets(page, urls)[0]
        (out / f"{stem}.html").write_text(page, encoding="utf8"); written.append(out / f"{stem}.html")
    else:
        rel = DECKS[a.name]
        deck, slides = deck_slides(rel, overrides)
        slides = [(sid, render(h, ".html", brand, fields, values, prefix, track)) for sid, h in slides]
        title = brand_transform(deck.get("title", TITLES[a.name]), brand).replace("(template)", "").strip(" —-")
        if values.get("client_name"):
            title = f"{title} · {values['client_name']}"
        (out / f"{stem}.html").write_text(deck_viewer(title, slides, brand), encoding="utf8"); written.append(out / f"{stem}.html")
        (out / f"{stem}.md").write_text(deck_outline(title, slides), encoding="utf8"); written.append(out / f"{stem}.md")
        if "pptx" in formats:
            pptx_result = build_pptx(title, slides, brand, out / f"{stem}.pptx", a.pptx_mode, a.pptx_fonts)
            if pptx_result:
                written.append(out / f"{stem}.pptx")
            else:
                skipped.append(f"{stem}.pptx: python-pptx is not installed (pip install python-pptx)")
    unfilled = [k for k in fields if k in track["unfilled"]] + sorted(track["unfilled"] - set(fields))
    manifest_path = None
    if a.publish_manifest:
        client = values.get("client_name") or values.get("client") or values.get("client_legal_name") or "Client"
        title = f"{client} – {CLIENT_TITLES[a.name]}"
        kind = artifact_kind(a.name)
        source = next((f for f in written if f.suffix == ".md"), None)
        if kind == "docs":
            page = out / f"{stem}.web.html"
            page.write_text(link_assets(md_page(source.read_text(encoding="utf8"), title, brand), urls)[0], encoding="utf8")
        else:
            page = next(f for f in written if f.suffix == ".html")
        manifest_path = out / f"{stem}.publish.json"
        manifest_path.write_text(json.dumps({
            "asset": a.name, "client": client, "title": title, "type": kind, "page": str(page),
            "source": str(source) if source else None,
            "deliver": [str(f) for f in written if f.suffix in (".docx", ".pptx")],
        }, indent=2, ensure_ascii=False), encoding="utf8")
    print(json.dumps({
        "asset": a.name,
        "override": bool(ov) if a.name not in DECKS else any((overrides / f).exists() for f in find_files(a.name)),
        "out": str(out),
        "files": [str(f) for f in written],
        "unfilled": unfilled,
        "left_blank": [k for k in fields if k in track["blank"]],
        "unused_values": sorted(k for k in values if k not in fields),
        "skipped": skipped,
        "pptx_mode": pptx_result["mode"] if pptx_result else None,
        "layout_issues": pptx_result["issues"] if pptx_result else [],
        "publish_manifest": str(manifest_path) if manifest_path else None,
    }, indent=2, ensure_ascii=False))


def mix(h, other, t):
    a, b = hex_rgb(h), hex_rgb(other)
    return "#%02X%02X%02X" % tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def contrast(a, b):
    la, lb = sorted([luminance(a), luminance(b)], reverse=True); return (la + 0.05) / (lb + 0.05)


def darken_until(h, bg, target):
    c = h
    for _ in range(40):
        if contrast(c, bg) >= target:
            return c
        c = mix(c, "#000000", 0.08)
    return c


def cmd_derive(a):
    root, cfg, overrides, brand_file = ws_paths(a.workspace)
    current = json.loads(brand_file.read_text(encoding="utf8")) if brand_file.exists() else {}
    base = load_brand(brand_file)
    acc = a.accent.upper(); ink = (a.ink or next(c["value"] for c in base["colors"] if c["role"] == "ink")).upper()
    paper = (a.paper or next(c["value"] for c in base["colors"] if c["role"] == "paper")).upper()
    acc_ink = darken_until(acc, paper, 4.5)
    dark_cand, light_cand = mix(acc, "#000000", 0.82), "#FFFFFF"
    dark_text = contrast(dark_cand, acc) >= contrast(light_cand, acc)
    on_text = dark_cand if dark_text else light_cand
    roles = {
        "accent": acc, "accentInk": acc_ink, "accentLight": mix(acc, "#FFFFFF", 0.35),
        "accentSoft": mix(acc, "#FFFFFF", 0.82), "accentDeep": mix(acc, "#000000", 0.55),
        "onAccentMuted": mix(acc, "#000000", 0.75) if dark_text else mix(acc, "#FFFFFF", 0.75),
        "onAccentText": on_text, "ink": ink, "inkAlt": mix(ink, "#000000", 0.1) if ink != "#000000" else ink,
        "darkBg": mix(ink, "#000000", 0.25), "paper": paper, "paperRaised": mix(paper, "#FFFFFF", 0.6),
    }
    new = dict(current)
    new["colors"] = [{"role": k, "value": v} for k, v in roles.items()]
    for key, attr in (("name", "name"), ("practiceName", "practice"), ("website", "website"), ("advisorName", "advisor")):
        if getattr(a, attr):
            new[key] = getattr(a, attr)
    fonts = new.get("fonts", {})
    fam = {}
    for key, attr in (("body", "body_font"), ("mono", "mono_font"), ("display", "display_font")):
        if getattr(a, attr):
            fonts[key] = {"value": getattr(a, attr)}; fam[key] = getattr(a, attr)
    if fam:
        merged = {k: (fonts.get(k, {}).get("value") or base["fonts"][k]["value"]) for k in ("body", "mono", "display")}
        q = "&".join("family=" + v.replace(" ", "+") + (":ital,wght@1,400..700" if k == "display" else ":wght@300..700")
                     for k, v in merged.items())
        fonts["googleFontsUrl"] = "https://fonts.googleapis.com/css2?" + q + "&display=swap"
    if fonts:
        new["fonts"] = fonts
    if a.logo_url:
        new["logo"] = {"imageUrl": a.logo_url}
    print(json.dumps(new, indent=2))
    print(f"\nContrast accentInk on paper: {contrast(acc_ink, paper):.2f} (needs 4.5)")
    print(f"Contrast ink on paper: {contrast(ink, paper):.2f} · text on accent: {contrast(on_text, acc):.2f}")
    if not a.dry_run:
        cfg.mkdir(parents=True, exist_ok=True); brand_file.write_text(json.dumps(new, indent=2, ensure_ascii=False), encoding="utf8")
        print("Saved", brand_file)


def all_assets():
    for name, rel in HTML_ASSETS.items():
        yield name, [rel]
    for name, rel in DOCS.items():
        yield name, [rel]
    for name, rel in DECKS.items():
        files = [rel + "/deck.json"] + [str(p.relative_to(ASSETS)) for p in sorted((ASSETS / rel / "slides").glob("*.html"))]
        yield name, files


def manifest(cfg):
    f = cfg / "overrides" / "manifest.json"
    return (json.loads(f.read_text()) if f.exists() else {}), f


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()[:16]


def cmd_list(a):
    root, cfg, overrides, _ = ws_paths(a.workspace)
    for name, files in all_assets():
        ov = [f for f in files if (overrides / f).exists()]
        print(f"{name:28} {'customised (' + str(len(ov)) + ' file' + ('s' if len(ov) != 1 else '') + ')' if ov else 'base'}")


def find_files(name):
    for n, files in all_assets():
        if n == name:
            return files
    sys.exit(f"Unknown asset '{name}'. Run: build_assets.py list")


def cmd_init(a):
    root, cfg, overrides, _ = ws_paths(a.workspace)
    m, mf = manifest(cfg)
    for rel in find_files(a.name):
        dst = overrides / rel
        if not dst.exists():
            dst.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(ASSETS / rel, dst)
        m[rel] = {"baseSha": sha(ASSETS / rel)}
        print("override:", dst)
    mf.parent.mkdir(parents=True, exist_ok=True); mf.write_text(json.dumps(m, indent=2))


def cmd_diff(a):
    root, cfg, overrides, _ = ws_paths(a.workspace)
    any_diff = False
    for rel in find_files(a.name):
        o = overrides / rel
        if o.exists():
            d = difflib.unified_diff((ASSETS / rel).read_text(encoding="utf8").splitlines(), o.read_text(encoding="utf8").splitlines(),
                                     f"base/{rel}", f"override/{rel}", lineterm="", n=1)
            for line in d:
                any_diff = True; print(line)
    if not any_diff:
        print("No differences from the base.")


def cmd_check(a):
    root, cfg, overrides, _ = ws_paths(a.workspace)
    m, _ = manifest(cfg); stale = 0
    for rel, info in m.items():
        if (overrides / rel).exists() and (ASSETS / rel).exists() and sha(ASSETS / rel) != info.get("baseSha"):
            stale += 1; print("base changed since override was made:", rel)
    for name in FILLABLE:
        for rel in find_files(name):
            o = overrides / rel
            if o.exists() and o.suffix in (".md", ".html") and PH.search((ASSETS / rel).read_text(encoding="utf8")) \
                    and not PH.search(o.read_text(encoding="utf8")):
                stale += 1
                print(f"{rel}: override has no {{{{key}}}} placeholders (made before 0.7.0); `fill` leaves its blanks as written. "
                      f"Diff it ({name}) and move your changes onto the base.")
    print("All overrides are on the current base." if not stale else f"{stale} override(s) need review (diff them and merge).")


def cmd_reset(a):
    root, cfg, overrides, _ = ws_paths(a.workspace)
    m, mf = manifest(cfg)
    for rel in find_files(a.name):
        o = overrides / rel
        if o.exists():
            o.unlink(); print("removed", o)
        m.pop(rel, None)
    if mf.parent.exists():
        mf.write_text(json.dumps(m, indent=2))


def cmd_visual(a):
    """Compare every built deck with its .pptx and every .docx with its markdown (visual_check.py)."""
    import visual_check as V
    root, cfg, overrides, brand_file = ws_paths(a.workspace)
    brand = load_brand(brand_file)
    assets = Path(a.assets).resolve() if a.assets else root / "yt-raise-assets"
    out = Path(a.out).resolve() if a.out else assets / "_check"
    browser, soffice = deck_render.find_browser(), V.find_soffice()
    if not browser or not soffice:
        sys.exit("visual-check needs " + " and ".join(n for n, ok in (("Chrome/Chromium (YT_RAISE_CHROME)", browser),
                                                                    ("LibreOffice (YT_RAISE_SOFFICE)", soffice)) if not ok))
    decks = [(f"decks/{n}", assets / "decks" / f"{n}.html") for n in DECKS]
    decks += [(f"clients/{v.parent.name}/{v.stem}", v) for v in sorted((assets / "clients").glob("*/*-deck.html"))]
    report, failures = {"threshold": a.threshold, "decks": [], "docs": []}, 0
    try:
        font_files = deck_render.font_files(brand["fonts"]["googleFontsUrl"], out / "fonts")
    except OSError as e:
        font_files = []; print("  ! could not download the brand fonts:", e, file=sys.stderr)
    for label, viewer in decks:
        pptx = viewer.with_suffix(".pptx")
        if not (viewer.exists() and pptx.exists()):
            continue
        slides = V.slides_from_viewer(viewer.read_text(encoding="utf8"))
        r = V.check_deck(label, slides, pptx, brand, browser, soffice, out / label.replace("/", "_"), a.threshold, font_files)
        report["decks"].append(r); failures += len(r["failures"])
        worst = max((x["diff"] for x in r["slides"]), default=0)
        print(f"{'✗' if r['failures'] else '✓'} {label}: {len(r['slides'])} slides, worst {worst}% differs")
        for f in r["failures"]:
            print("    ", f)
    docs = [d for d in sorted((assets / "docs").glob("*.md")) + sorted((assets / "clients").glob("*/*.md"))
            if d.with_suffix(".docx").exists()]
    for md in docs:
        missing = V.check_doc(md, md.with_suffix(".docx"))
        report["docs"].append({"doc": str(md.relative_to(assets)), "missing": missing}); failures += len(missing)
        print(f"{'✗' if missing else '✓'} {md.relative_to(assets).with_suffix('.docx')}"
              + (f": {len(missing)} line(s) of the markdown are not in it" if missing else ""))
        for m in missing[:5]:
            print("     missing:", m)
    if not report["decks"] and not docs:
        sys.exit(f"Nothing to check in {assets}: run build (and fill) first.")
    out.mkdir(parents=True, exist_ok=True)
    (out / "report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf8")
    print("Report and side-by-sides in", out)
    sys.exit(1 if failures else 0)


def cmd_fonts(a):
    """Download the brand's Google Fonts as TTF; --install puts them where PowerPoint and LibreOffice look."""
    root, cfg, overrides, brand_file = ws_paths(a.workspace)
    brand = load_brand(brand_file)
    out = Path(a.out).resolve() if a.out else root / "yt-raise-assets" / "fonts"
    files = deck_render.font_files(brand["fonts"]["googleFontsUrl"], out)
    print(f"{len(files)} font files in {out}")
    if a.install:
        home = Path.home()
        if sys.platform == "darwin":
            targets = [home / "Library/Fonts", home / "Library/Application Support/LibreOffice/4/user/fonts"]
        elif sys.platform.startswith("win"):
            targets = [Path(os.environ.get("LOCALAPPDATA", home)) / "Microsoft/Windows/Fonts"]
        else:
            targets = [home / ".local/share/fonts"]
        for t in targets:
            t.mkdir(parents=True, exist_ok=True)
            for f in files:
                shutil.copy2(f, t / f.name)
            print("Installed into", t)
        if shutil.which("fc-cache"):
            subprocess.run(["fc-cache", "-f"], capture_output=True)


HREF = re.compile(r'href="([^"]*)"')
SCRIPT = re.compile(r"<script\b.*?</script>", re.S | re.I)  # hrefs a page's own script builds aren't links


def cmd_check_links(a):
    """Every link a published page carries must open for the person who published it (Perry, 19 Oct
    2026: links left local, or pointing at another advisor's private artifacts, were 404s for Jack)."""
    root, _cfg, _ov, _bf = ws_paths(a.workspace)
    out = Path(a.out).resolve() if a.out else root / "yt-raise-assets"
    stage = out / "_artifact"
    if not stage.exists():
        sys.exit(f"Nothing staged in {stage}: run `build --publish-manifest` first.")
    urls = load_urls(a.urls)
    mine = {u.split("#")[0] for u in urls.values()}
    problems, checked = [], 0
    for page in sorted(stage.glob("*.html")):
        for href in HREF.findall(SCRIPT.sub("", page.read_text(encoding="utf8"))):
            target = html.unescape(href)
            if not target or target.startswith(("#", "mailto:", "tel:", "javascript:")):
                continue
            checked += 1
            base = target.split("#")[0]
            if not re.match(r"^https?://", target):
                problems.append({"page": page.stem, "href": target, "problem": "local link: a 404 once published"})
            elif re.match(r"^https://claude\.ai/(code/)?artifact/", base) and base not in mine:
                problems.append({"page": page.stem, "href": target,
                                 "problem": "an artifact that isn't in this registry (someone else's, or gone)"})
    print(json.dumps({"pages": len(list(stage.glob("*.html"))), "links": checked, "ok": not problems,
                      "problems": problems}, indent=2, ensure_ascii=False))
    sys.exit(1 if problems else 0)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--workspace", help="practice working folder (default: current folder)")
    sp = ap.add_subparsers(dest="cmd", required=True)
    b = sp.add_parser("build", help="build the playbook and every asset (unfilled) into yt-raise-assets/")
    b.add_argument("--only", help="comma-separated asset names (default: all)")
    b.add_argument("--formats", help="html,pptx,docx (default: all three)")
    b.add_argument("--out", help="output folder (default: <workspace>/yt-raise-assets)")
    b.add_argument("--publish-manifest", action="store_true",
                   help="stage each asset's web page in <out>/_artifact/ and write <out>/publish.json, one entry per artifact")
    b.add_argument("--urls", help="JSON file of asset name -> artifact URL (from the asset registry): links between assets point there")
    b.add_argument("--pptx-mode", choices=PPTX_MODES, default="design",
                   help="design: editable shapes laid out like the HTML (default; needs Chrome/Chromium); "
                        "image: each slide as a picture, exact but not editable; text: the text-only layout")
    b.add_argument("--pptx-fonts", choices=("brand", "fallback"), default="brand",
                   help="brand: the brand's fonts (install them, or Google Slides has them); fallback: the safe "
                        "fallback fonts from brand.json, for a machine that has none of them")
    fl = sp.add_parser("fields", help="print a fillable asset's placeholders as JSON [{key, description}]")
    fl.add_argument("name", help="a fillable asset: " + ", ".join(FILLABLE))
    fi = sp.add_parser("fill", help="write a fillable asset filled for one client",
                       description="Fill one asset for one client. Values: a flat JSON object of key -> string "
                                   "(see `fields`). Writes markdown + .docx (documents), .html (pages), or the HTML deck "
                                   "viewer + a markdown outline + .pptx (decks); .docx/.pptx only when python-docx / "
                                   "python-pptx are installed. Uses the practice's override and brand. A key with no value "
                                   "is written as [to confirm: key]. Prints JSON: out, files, unfilled, left_blank, "
                                   "unused_values, skipped.")
    fi.add_argument("name", help="a fillable asset: " + ", ".join(FILLABLE))
    fi.add_argument("--values", required=True, help="JSON file of key -> string")
    fi.add_argument("--out", help="output folder (default: <workspace>/yt-raise-assets/clients/<slug of client_name>)")
    fi.add_argument("--formats", help="limit the optional formats, e.g. md,html (default: html,md,pptx,docx)")
    fi.add_argument("--publish-manifest", action="store_true",
                    help="write <out>/<file>.publish.json: this client's own artifact, titled '<client> – <Asset>'")
    fi.add_argument("--urls", help="JSON file of asset name -> artifact URL: links to the practice's assets point there")
    fi.add_argument("--pptx-mode", choices=PPTX_MODES, default="design",
                   help="design: editable shapes laid out like the HTML (default; needs Chrome/Chromium); "
                        "image: each slide as a picture, exact but not editable; text: the text-only layout")
    fi.add_argument("--pptx-fonts", choices=("brand", "fallback"), default="brand",
                   help="brand: the brand's fonts (install them, or Google Slides has them); fallback: the safe "
                        "fallback fonts from brand.json, for a machine that has none of them")
    d = sp.add_parser("derive-brand", help="compute every colour role from an accent and save .yt-raise/brand.json")
    d.add_argument("--accent", required=True)
    for f in ("ink", "paper", "name", "practice", "website", "advisor", "logo-url", "body-font", "mono-font", "display-font"):
        d.add_argument("--" + f)
    d.add_argument("--dry-run", action="store_true")
    sp.add_parser("list", help="every asset and whether the practice has customised it")
    for c, h in (("init-override", "copy a base asset into .yt-raise/overrides for editing"),
                 ("diff", "unified diff of an override against the current base"),
                 ("reset", "remove an override (the base is used again)")):
        x = sp.add_parser(c, help=h); x.add_argument("name", help="asset name (see list)")
    sp.add_parser("check-updates", help="overrides whose base changed since they were made")
    ck = sp.add_parser("check-links", help="fail on any staged link that would 404 once published")
    ck.add_argument("--urls", help="JSON file of asset name -> artifact URL: this person's registry")
    ck.add_argument("--out", help="built assets folder (default: <workspace>/yt-raise-assets)")
    vc = sp.add_parser("visual-check", help="compare each built deck with its .pptx and each .docx with its markdown")
    vc.add_argument("--assets", help="built assets folder (default: <workspace>/yt-raise-assets); checks decks/, docs/ and clients/*/")
    vc.add_argument("--out", help="where the side-by-sides and report.json go (default: <assets>/_check)")
    vc.add_argument("--threshold", type=float, default=8.0, help="percent of a slide allowed to differ (default 8)")
    fo = sp.add_parser("fonts", help="download the brand's fonts as TTF (yt-raise-assets/fonts/)")
    fo.add_argument("--out", help="folder (default: <workspace>/yt-raise-assets/fonts)")
    fo.add_argument("--install", action="store_true", help="also install them for this user (PowerPoint, LibreOffice)")
    a = ap.parse_args()
    {"build": cmd_build, "fields": cmd_fields, "fill": cmd_fill, "derive-brand": cmd_derive, "list": cmd_list, "init-override": cmd_init,
     "diff": cmd_diff, "check-updates": cmd_check, "check-links": cmd_check_links, "reset": cmd_reset,
     "visual-check": cmd_visual, "fonts": cmd_fonts}[a.cmd](a)


if __name__ == "__main__":
    main()
