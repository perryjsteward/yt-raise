"""Render the HTML decks to PowerPoint so the .pptx is the same design, not a text-only copy.

The slide HTML is the one definition of a slide. A headless Chromium lays it out at 1920x1080, exactly
as the deck viewer shows it, and a script in the page reads back every box (fill, border, radius,
shadow), every run of text (font, size, weight, colour, spacing, alignment), every table and image,
with its position. The .pptx is drawn from that geometry with native shapes and text boxes, so every
word stays editable and nothing has to be laid out twice. Brand changes and customised slides reach
the .pptx the same way they reach the HTML, because both are rendered from the same branded HTML.

Modes
  design  native, editable shapes at the browser's positions (the default; needs a Chromium)
  image   each slide as one full-bleed picture with the speaker notes (exact, not editable; needs a Chromium)
  text    the old text-only layout, used when no browser can be found

The browser is any Chrome, Chromium or Edge: $YT_RAISE_CHROME, Playwright's Chromium, or one on the
PATH or in the usual install folders. It runs headless with its own throwaway profile.
"""
import glob, json, math, os, platform, re, shutil, subprocess, tempfile, urllib.request
from pathlib import Path

W, H = 1920, 1080
EMU = 6350          # 13.333 in = 12192000 EMU across 1920 px
PT = 0.5            # 1 px on the slide = 0.5 pt in PowerPoint (960 pt across)
COLS = 3            # slides per row in the layout page (keeps the screenshot inside Chrome's limits)

# The look of a slide, shared by the deck viewer and the layout page so both lay out the same way.
SLIDE_CSS = """
.deck section{position:absolute;inset:0;width:1920px;height:1080px;box-sizing:border-box;overflow:hidden}
.deck section p,.deck section h1,.deck section h2,.deck section h3,.deck section ul{margin:0}
.deck section table{border-collapse:collapse;width:100%}
.deck section td,.deck section th{padding:14px 12px;border-top:1px solid rgba(128,128,128,.25);vertical-align:top}
.deck section aside{display:none}
x-icon{display:inline-block;border-radius:50%;background:currentColor;opacity:.35}
"""

# Runs in the layout page once the fonts have loaded; writes its result into <script id="geometry">.
EXTRACT_JS = r"""
(function(){
var SLIDE_W=1920, SLIDE_H=1080;
function num(v){return parseFloat(v)||0}
function r2(v){return Math.round(v*100)/100}
function col(c,op){
  if(!c)return null; var m=c.match(/rgba?\(([^)]*)\)/); if(!m)return null;
  var p=m[1].split(/[\s,\/]+/).filter(function(x){return x!==''}).map(parseFloat);
  var a=(p.length>3?p[3]:1)*(op==null?1:op); if(a<=0.004)return null;
  return {hex:p.slice(0,3).map(function(x){var h=Math.round(x).toString(16);return h.length<2?'0'+h:h}).join('').toUpperCase(),a:r2(a)};
}
function opacity(el,root){var o=1;for(var e=el;e&&e!==root.parentNode;e=e.parentElement)o*=num(getComputedStyle(e).opacity)||0;return o}
function family(cs){return cs.fontFamily.split(',')[0].trim().replace(/^["']|["']$/g,'')}
function inline(cs){return cs.display==='inline'||cs.display==='contents'}
function skip(el){return /^(ASIDE|SCRIPT|STYLE|TEMPLATE)$/.test(el.tagName)}
function hasText(el){
  for(var i=0;i<el.childNodes.length;i++){var c=el.childNodes[i];
    if(c.nodeType===3&&c.data.trim())return true;
    if(c.nodeType===1&&!skip(c)&&inline(getComputedStyle(c))&&hasText(c))return true;}
  return false;
}
function runs(el,root){
  var out=[];
  (function walk(node){
    node.childNodes.forEach(function(c){
      if(c.nodeType===3){
        var p=c.parentElement, cs=getComputedStyle(p), t=c.data;
        if(!/^pre/.test(cs.whiteSpace))t=t.replace(/\s+/g,' ');
        if(!t)return;
        var dec=cs.textDecorationLine||'';
        out.push({t:t,font:family(cs),size:num(cs.fontSize),weight:num(cs.fontWeight),italic:cs.fontStyle==='italic',
          color:col(cs.color,opacity(p,root)),ls:cs.letterSpacing==='normal'?0:num(cs.letterSpacing),
          caps:cs.textTransform==='uppercase',u:dec.indexOf('underline')>=0});
      } else if(c.nodeType===1){
        if(c.tagName==='BR'){out.push({br:1});return}
        var cs2=getComputedStyle(c); if(cs2.display==='none'||skip(c))return;
        if(inline(cs2))walk(c);
      }
    });
  })(el);
  // collapse white space the way the browser does: across runs, and at the start and end of each line
  var res=[], atStart=true;
  out.forEach(function(r){
    if(r.br){ if(res.length&&!res[res.length-1].br)res[res.length-1].t=res[res.length-1].t.replace(/ $/,''); res.push(r); atStart=true; return }
    var t=r.t; if(atStart||(res.length&&!res[res.length-1].br&&/ $/.test(res[res.length-1].t)))t=t.replace(/^ /,'');
    if(!t)return; r.t=t; res.push(r); atStart=false;
  });
  while(res.length&&res[res.length-1].br)res.pop();
  if(res.length)res[res.length-1].t=res[res.length-1].t.replace(/ $/,'');
  return res.filter(function(r){return r.br||r.t});
}
// glyphs reach past a tight line box (line-height 1.05) by up to a third of the font size; that is not overflow
function slackOf(t){return Math.max(3,Math.max.apply(null,[0].concat(t.runs.filter(function(r){return !r.br}).map(function(r){return r.size})))*0.34)}
function rel(r,o){return {x:r2(r.left-o.left),y:r2(r.top-o.top),w:r2(r.width),h:r2(r.height)}}
function textExtent(el,o){
  var rg=document.createRange(); rg.selectNodeContents(el);
  var rs=[].slice.call(rg.getClientRects()).filter(function(r){return r.width>0.5&&r.height>0.5});
  if(!rs.length)return null;
  var tops={}; rs.forEach(function(r){tops[Math.round(r.top/4)]=1});
  var x1=Math.min.apply(null,rs.map(function(r){return r.left})), y1=Math.min.apply(null,rs.map(function(r){return r.top}));
  var x2=Math.max.apply(null,rs.map(function(r){return r.right})), y2=Math.max.apply(null,rs.map(function(r){return r.bottom}));
  return {x:r2(x1-o.left),y:r2(y1-o.top),w:r2(x2-x1),h:r2(y2-y1),lines:Object.keys(tops).length};
}
function sides(cs,op){
  return ['Top','Right','Bottom','Left'].map(function(s){
    var w=num(cs['border'+s+'Width']), st=cs['border'+s+'Style'], c=col(cs['border'+s+'Color'],op);
    return (w>0&&st!=='none'&&st!=='hidden'&&c)?{w:w,style:st,c:c}:null;
  });
}
function shadow(cs,op){
  var s=cs.boxShadow; if(!s||s==='none')return null;
  var m=s.match(/(rgba?\([^)]*\))\s+(-?[\d.]+)px\s+(-?[\d.]+)px\s+([\d.]+)px/); if(!m)return null;
  var c=col(m[1],op); return c?{c:c,x:num(m[2]),y:num(m[3]),blur:num(m[4])}:null;
}
function textBlock(el,cs,o,root){
  var r=el.getBoundingClientRect();
  var pad=[num(cs.paddingTop)+num(cs.borderTopWidth),num(cs.paddingRight)+num(cs.borderRightWidth),
           num(cs.paddingBottom)+num(cs.borderBottomWidth),num(cs.paddingLeft)+num(cs.borderLeftWidth)];
  var b=rel(r,o);
  var t={runs:runs(el,root),align:(cs.textAlign==='start'?'left':cs.textAlign==='end'?'right':cs.textAlign),
    lh:cs.lineHeight==='normal'?null:num(cs.lineHeight),pad:pad.map(r2),nowrap:/nowrap|pre$/.test(cs.whiteSpace),
    content:{x:r2(b.x+pad[3]),y:r2(b.y+pad[0]),w:r2(b.w-pad[1]-pad[3]),h:r2(b.h-pad[0]-pad[2])},
    ext:textExtent(el,o)};
  if(el.tagName==='LI'){ var ls=cs.listStyleType; t.bullet=ls==='none'?null:(ls==='decimal'?'num':'disc'); }
  return t;
}
var slides=[].slice.call(document.querySelectorAll('.slide'));
var result=slides.map(function(wrap){
  var o=wrap.getBoundingClientRect(), sec=wrap.querySelector('section'), items=[], issues=[], texts=[];
  if(!sec)return {bg:null,items:[],issues:[]};
  var scs=getComputedStyle(sec);
  function boxOf(el,cs,op){
    var bg=col(cs.backgroundColor,op), sd=sides(cs,op), sh=shadow(cs,op);
    if(!bg&&!sh&&!sd.some(Boolean))return null;
    var b=rel(el.getBoundingClientRect(),o);
    var uni=sd[0]&&sd.every(function(s){return s&&s.w===sd[0].w&&s.style===sd[0].style&&s.c.hex===sd[0].c.hex&&s.c.a===sd[0].c.a});
    return {type:'box',x:b.x,y:b.y,w:b.w,h:b.h,fill:bg,radius:r2(num(cs.borderTopLeftRadius)),
      border:uni?sd[0]:null,sides:uni?null:sd,shadow:sh,id:el.id||null};
  }
  function cardOf(el){
    for(var e=el.parentElement;e&&e!==sec;e=e.parentElement){var cs=getComputedStyle(e);
      if(col(cs.backgroundColor)||sides(cs).some(Boolean))return e;}
    return null;
  }
  function label(el){return (el.textContent||'').replace(/\s+/g,' ').trim().slice(0,70)}
  (function walk(el){
    [].slice.call(el.children).forEach(function(c){
      if(skip(c))return; var cs=getComputedStyle(c);
      if(cs.display==='none'||cs.visibility==='hidden')return;
      var op=opacity(c,sec);
      if(c.tagName==='TABLE'){
        var tb=rel(c.getBoundingClientRect(),o), rows=[].slice.call(c.rows);
        var colsW=rows.length?[].slice.call(rows[0].cells).map(function(td){return r2(td.getBoundingClientRect().width)}):[];
        items.push({type:'table',x:tb.x,y:tb.y,w:tb.w,h:tb.h,cols:colsW,rows:rows.map(function(tr){
          return {h:r2(tr.getBoundingClientRect().height),cells:[].slice.call(tr.cells).map(function(td){
            var tcs=getComputedStyle(td), t=textBlock(td,tcs,o,sec);
            t.valign=tcs.verticalAlign==='middle'?'middle':tcs.verticalAlign==='bottom'?'bottom':'top';
            t.fill=col(tcs.backgroundColor,op); t.sides=sides(tcs,op);
            texts.push({el:td,ext:t.ext,content:t.content,label:label(td),slack:slackOf(t)});
            return t;})};
        })});
        return;
      }
      if(c.tagName==='IMG'){
        var ib=rel(c.getBoundingClientRect(),o);
        items.push({type:'img',src:c.currentSrc||c.src,x:ib.x,y:ib.y,w:ib.w,h:ib.h});
        return;
      }
      var box=boxOf(c,cs,op), text=!inline(cs)&&hasText(c)?textBlock(c,cs,o,sec):null;
      if(box){ if(text)box.text=text; items.push(box); }
      else if(text){ items.push({type:'text',text:text,id:c.id||null}); }
      if(text){ texts.push({el:c,ext:text.ext,content:text.content,label:label(c),slack:slackOf(text)}); }
      walk(c);
    });
  })(sec);
  // what a filled-in value or a long edit can break: text off the slide, out of its card, or onto other text
  texts.forEach(function(t){
    var e=t.ext; if(!e)return;
    var v=t.slack;
    if(e.x< -2||e.y< -v||e.x+e.w>SLIDE_W+2||e.y+e.h>SLIDE_H+v)issues.push({kind:'off-slide',text:t.label});
    else if(e.x+e.w>t.content.x+t.content.w+3||e.y+e.h>t.content.y+t.content.h+v)issues.push({kind:'overflows-box',text:t.label});
    var card=cardOf(t.el);
    if(card){var cb=rel(card.getBoundingClientRect(),o);
      if(e.x<cb.x-2||e.y<cb.y-v||e.x+e.w>cb.x+cb.w+2||e.y+e.h>cb.y+cb.h+v)issues.push({kind:'spills-out-of-card',text:t.label});}
  });
  for(var i=0;i<texts.length;i++)for(var j=i+1;j<texts.length;j++){
    var a=texts[i], b=texts[j]; if(!a.ext||!b.ext||a.el.contains(b.el)||b.el.contains(a.el))continue;
    var ix=Math.min(a.ext.x+a.ext.w,b.ext.x+b.ext.w)-Math.max(a.ext.x,b.ext.x), iy=Math.min(a.ext.y+a.ext.h,b.ext.y+b.ext.h)-Math.max(a.ext.y,b.ext.y);
    if(ix>4&&iy>a.slack+b.slack)issues.push({kind:'overlaps',text:a.label+'  <>  '+b.label});
  }
  return {id:sec.id||null,bg:col(scs.backgroundColor),items:items,issues:issues};
});
var s=document.createElement('script'); s.type='application/json'; s.id='geometry';
s.textContent=JSON.stringify(result).replace(/</g,'\\u003c'); document.body.appendChild(s);
})();
"""


def layout_page(slides, fonts_url, extract):
    """One page holding every slide in its own 1920x1080 frame, COLS to a row."""
    frames = "\n".join(f'<div class="slide">{h}</div>' for h in slides)
    script = ("<script>document.fonts.ready.then(function(){" + EXTRACT_JS + "});</script>") if extract else ""
    return ("<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\">"
            f"<link rel=\"stylesheet\" href=\"{fonts_url}\"><style>html,body{{margin:0;background:#fff}}"
            f".deck{{width:{COLS * W}px;display:flex;flex-wrap:wrap}}"
            f".slide{{position:relative;width:{W}px;height:{H}px;overflow:hidden;flex:none}}{SLIDE_CSS}</style>"
            f"</head><body><div class=\"deck\">{frames}</div>{script}</body></html>")


# ---------------------------------------------------------------- the browser
def find_browser():
    env = os.environ.get("YT_RAISE_CHROME")
    if env:
        return env if Path(env).exists() else None
    home = Path.home()
    caches = [home / "Library/Caches/ms-playwright", home / ".cache/ms-playwright",
              Path(os.environ.get("LOCALAPPDATA", "")) / "ms-playwright"]
    # Playwright's headless shell first: it is built for this. Its full "Chrome for Testing" can hang
    # in --dump-dom on macOS, so that one is the last resort.
    for c in caches:
        for pat in ("chromium_headless_shell-*/chrome-*/chrome-headless-shell",
                    "chromium_headless_shell-*/chrome-*/headless_shell",
                    "chromium_headless_shell-*/chrome-*/chrome-headless-shell.exe"):
            hits = sorted(glob.glob(str(c / pat)))
            if hits:
                return hits[-1]
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome",
                 "microsoft-edge", "msedge"):
        p = shutil.which(name)
        if p:
            return p
    for p in ("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
              "/Applications/Chromium.app/Contents/MacOS/Chromium",
              "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
              r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"):
        if Path(p).exists():
            return p
    for c in caches:
        for pat in ("chromium-*/chrome-linux*/chrome", "chromium-*/chrome-win*/chrome.exe",
                    "chromium-*/chrome-mac*/Chromium.app/Contents/MacOS/Chromium",
                    "chromium-*/chrome-mac*/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing"):
            hits = sorted(glob.glob(str(c / pat)))
            if hits:
                return hits[-1]
    return None


def run_browser(browser, page_file, args, timeout=120):
    with tempfile.TemporaryDirectory(prefix="raise-chrome-") as profile:
        cmd = [browser, "--headless", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
               "--no-first-run", "--no-default-browser-check", "--disable-extensions", f"--user-data-dir={profile}",
               "--virtual-time-budget=20000", *args]
        if platform.system() == "Linux" and hasattr(os, "geteuid") and os.geteuid() == 0:
            cmd.insert(1, "--no-sandbox")  # Chromium refuses to run as root (containers) without it
        res = subprocess.run(cmd + [Path(page_file).resolve().as_uri()], capture_output=True, timeout=timeout)
    return res


def layout(browser, slides, fonts_url):
    """Each slide's geometry, as the browser lays it out: [{id, bg, items, issues}]."""
    with tempfile.TemporaryDirectory(prefix="raise-layout-") as tmp:
        page = Path(tmp) / "layout.html"
        page.write_text(layout_page(slides, fonts_url, True), encoding="utf8")
        res = run_browser(browser, page, ["--dump-dom"])
    m = re.search(r'<script type="application/json" id="geometry">(.*?)</script>', res.stdout.decode("utf8", "replace"), re.S)
    if not m:
        raise RuntimeError("the browser returned no layout: " + res.stderr.decode("utf8", "replace")[-400:])
    return json.loads(m.group(1))


def screenshots(browser, slides, fonts_url, out_dir, stem="slide"):
    """Each slide as a 1920x1080 PNG in out_dir; returns the paths in slide order."""
    from PIL import Image
    out_dir = Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for start in range(0, len(slides), COLS * 4):        # at most 4 rows a shot: 5760x4320
        chunk = slides[start:start + COLS * 4]
        rows = math.ceil(len(chunk) / COLS)
        with tempfile.TemporaryDirectory(prefix="raise-shot-") as tmp:
            page = Path(tmp) / "shot.html"; shot = Path(tmp) / "shot.png"
            page.write_text(layout_page(chunk, fonts_url, False), encoding="utf8")
            run_browser(browser, page, [f"--window-size={COLS * W},{rows * H}", f"--screenshot={shot}"])
            if not shot.exists():
                raise RuntimeError("the browser did not write a screenshot")
            img = Image.open(shot).convert("RGB")
            for k in range(len(chunk)):
                x, y = (k % COLS) * W, (k // COLS) * H
                p = out_dir / f"{stem}-{start + k + 1:02d}.png"
                img.crop((x, y, x + W, y + H)).save(p); paths.append(p)
    return paths


# ---------------------------------------------------------------- PowerPoint
def font_roles(brand):
    """family -> (role, fallback). Fallbacks come from brand.json (fonts.<role>.fallback)."""
    defaults = {"body": "Arial", "display": "Georgia", "mono": "Courier New"}
    out = {}
    for role in ("body", "display", "mono"):
        f = brand["fonts"][role]
        out[f["value"]] = (role, f.get("fallback") or defaults[role])
    return out


PITCH = {"body": "34", "display": "18", "mono": "49"}   # variable+swiss, variable+roman, fixed+modern


def apply_theme(prs, brand):
    """Give the deck's theme the brand's colours and fonts, so a slide added in PowerPoint is on brand too."""
    from pptx.opc.constants import RELATIONSHIP_TYPE as RT
    theme = prs.slide_master.part.part_related_by(RT.THEME)
    xml = theme.blob.decode("utf8")
    c = {x["role"]: x["value"].lstrip("#").upper() for x in brand["colors"]}
    slots = {"dk1": c["ink"], "lt1": "FFFFFF", "dk2": c["darkBg"], "lt2": c["paper"], "accent1": c["accent"],
             "accent2": c["accentInk"], "accent3": c["accentLight"], "accent4": c["accentDeep"], "accent5": "6E6B62",
             "accent6": "4D4B45", "hlink": c["accentInk"], "folHlink": c["accentDeep"]}
    for slot, val in slots.items():
        xml = re.sub(rf"<a:{slot}>.*?</a:{slot}>", f'<a:{slot}><a:srgbClr val="{val}"/></a:{slot}>', xml, flags=re.S)
    f = brand["fonts"]
    for tag, role in (("majorFont", "display"), ("minorFont", "body")):
        xml = re.sub(rf"(<a:{tag}>\s*<a:latin typeface=\")[^\"]*(\"[^>]*/>)",
                     lambda m: m.group(1) + f[role]["value"] + m.group(2), xml)
    xml = re.sub(r'(<a:theme [^>]*name=")[^"]*"', lambda m: m.group(1) + brand["practiceName"] + '"', xml)
    xml = re.sub(r'(<a:clrScheme name=")[^"]*"', lambda m: m.group(1) + brand["practiceName"] + '"', xml)
    xml = re.sub(r'(<a:fontScheme name=")[^"]*"', lambda m: m.group(1) + brand["practiceName"] + '"', xml)
    theme._blob = xml.encode("utf8")


def _rgb(c):
    from pptx.dml.color import RGBColor
    return RGBColor.from_string(c["hex"])


def _alpha(parent, a):
    """Set the alpha of the srgbClr just written under parent (a solidFill)."""
    from pptx.oxml.ns import qn
    if a >= 0.999:
        return
    clr = parent.find(".//" + qn("a:srgbClr"))
    if clr is not None:
        el = clr.makeelement(qn("a:alpha"), {"val": str(int(round(a * 100000)))}); clr.append(el)


def lead_shift(t):
    """PowerPoint and LibreOffice put a line's extra leading above it; CSS splits it above and below.
    The text has to move up by half the leading beyond the font's own line (about 1.1 em) to sit where it did."""
    first = next((r for r in t["runs"] if not r.get("br")), None)
    if not first or not t.get("lh"):
        return 0.0
    return max(0.0, (t["lh"] - 1.1 * first["size"]) / 2)


def blend(c, bg_hex):
    """A translucent colour flattened onto the slide's colour, for places PowerPoint ignores alpha (table borders)."""
    if c["a"] >= 0.999 or not bg_hex:
        return c["hex"]
    a, b = [int(c["hex"][i:i + 2], 16) for i in (0, 2, 4)], [int(bg_hex[i:i + 2], 16) for i in (0, 2, 4)]
    return "".join("%02X" % round(a[i] * c["a"] + b[i] * (1 - c["a"])) for i in range(3))


def _no_style(shape):
    from pptx.oxml.ns import qn
    st = shape._element.find(qn("p:style"))
    if st is not None:
        shape._element.remove(st)


class Writer:
    def __init__(self, brand, fonts="brand"):
        self.roles = font_roles(brand); self.fonts = fonts; self.warnings = []; self.bg = None

    def font(self, family):
        role, fallback = self.roles.get(family, (None, None))
        if role is None:
            role = "mono" if "mono" in family.lower() else "body"
        return (fallback if self.fonts == "fallback" and fallback else family), role

    def write_runs(self, tf, t, scale=1.0):
        """Fill a text frame with a text block's runs: one paragraph, <br> as a line break."""
        from pptx.util import Pt
        from pptx.enum.text import PP_ALIGN
        from pptx.oxml.ns import qn
        para = tf.paragraphs[0]
        para.alignment = {"center": PP_ALIGN.CENTER, "right": PP_ALIGN.RIGHT, "justify": PP_ALIGN.JUSTIFY}.get(t["align"], PP_ALIGN.LEFT)
        runs = t["runs"]
        first = next((r for r in runs if not r.get("br")), None)
        if first is None:
            return
        if t.get("lh"):
            para.line_spacing = Pt(t["lh"] * PT)
        para.space_before = Pt(0); para.space_after = Pt(0)
        if t.get("bullet"):
            ind = first["size"] * 1.1
            pPr = para._p.get_or_add_pPr()
            pPr.set("marL", str(int(ind * EMU))); pPr.set("indent", str(int(-ind * EMU)))
            if t["bullet"] == "num":
                pPr.append(pPr.makeelement(qn("a:buAutoNum"), {"type": "arabicPeriod"}))
            else:
                pPr.append(pPr.makeelement(qn("a:buChar"), {"char": "•"}))
        for r in runs:
            if r.get("br"):
                para.add_line_break(); continue
            run = para.add_run(); run.text = r["t"]
            fam, role = self.font(r["font"])
            f = run.font; f.size = Pt(r["size"] * PT * scale); f.bold = r["weight"] >= 600; f.italic = r["italic"]
            f.name = fam
            rPr = run._r.get_or_add_rPr()
            latin = rPr.find(qn("a:latin"))
            if latin is not None:
                latin.set("pitchFamily", PITCH[role]); latin.set("charset", "0")
            if r.get("color"):
                f.color.rgb = _rgb(r["color"]); _alpha(rPr.find(qn("a:solidFill")), r["color"]["a"])
            if r.get("ls"):
                rPr.set("spc", str(int(round(r["ls"] * PT * 100))))
            if r.get("caps"):
                rPr.set("cap", "all")
            if r.get("u"):
                f.underline = True

    def frame(self, tf, t, inset=(0, 0, 0, 0)):
        from pptx.util import Emu
        from pptx.enum.text import MSO_AUTO_SIZE, MSO_ANCHOR
        inset = list(inset); inset[0] = max(0.0, inset[0] - lead_shift(t))
        tf.margin_top, tf.margin_right, tf.margin_bottom, tf.margin_left = (Emu(int(v * EMU)) for v in inset)
        ext = t.get("ext") or {}
        tf.word_wrap = not (t.get("nowrap") or ext.get("lines", 2) <= 1)
        tf.auto_size = MSO_AUTO_SIZE.NONE
        tf.vertical_anchor = MSO_ANCHOR.TOP
        self.write_runs(tf, t)

    def text(self, slide, t):
        """A text box on the text's content box, a little wider so a near-full line does not wrap."""
        from pptx.util import Emu
        c = dict(t["content"]); ext = t.get("ext") or {}
        single = t.get("nowrap") or ext.get("lines", 2) <= 1
        slack = 0 if not single else max(8.0, c["w"] * 0.04)
        if single and ext:          # a single line: fit the box to the line, grown on the side text grows to
            c["w"] = max(c["w"], ext["w"])
        if t.get("bullet"):
            ind = t["runs"][0]["size"] * 1.1 if t["runs"] and not t["runs"][0].get("br") else 30
            c["x"] -= ind; c["w"] += ind
        x = c["x"] - (slack if t["align"] == "right" else slack / 2 if t["align"] == "center" else 0)
        tb = slide.shapes.add_textbox(Emu(int(x * EMU)), Emu(int((c["y"] - lead_shift(t)) * EMU)), Emu(int((c["w"] + slack) * EMU)),
                                      Emu(int(max(c["h"], 1) * EMU)))
        self.frame(tb.text_frame, t, (lead_shift(t), 0, 0, 0))   # the box moved up; frame() takes the shift back off
        return tb

    def box(self, slide, b):
        from pptx.util import Emu
        from pptx.enum.shapes import MSO_SHAPE
        from pptx.enum.dml import MSO_LINE
        from pptx.oxml.ns import qn
        x, y, w, h = b["x"], b["y"], b["w"], b["h"]
        border = b.get("border"); t = b.get("text")
        shp = None
        if b.get("fill") or border or b.get("shadow") or t:
            ins = border["w"] / 2 if border else 0      # PowerPoint centres a line on the edge; CSS draws it inside
            r = min(b.get("radius") or 0, w / 2, h / 2)
            kind = MSO_SHAPE.ROUNDED_RECTANGLE if r > 0.5 else MSO_SHAPE.RECTANGLE
            shp = slide.shapes.add_shape(kind, Emu(int((x + ins) * EMU)), Emu(int((y + ins) * EMU)),
                                         Emu(int(max(w - 2 * ins, 1) * EMU)), Emu(int(max(h - 2 * ins, 1) * EMU)))
            _no_style(shp)
            if kind == MSO_SHAPE.ROUNDED_RECTANGLE:
                shp.adjustments[0] = max(0.0, min(0.5, (r - ins) / max(min(w, h) - 2 * ins, 1)))
            if b.get("fill"):
                shp.fill.solid(); shp.fill.fore_color.rgb = _rgb(b["fill"])
                _alpha(shp._element.spPr.find(qn("a:solidFill")), b["fill"]["a"])
            else:
                shp.fill.background()
            if border:
                shp.line.width = Emu(int(border["w"] * EMU)); shp.line.color.rgb = _rgb(border["c"])
                _alpha(shp._element.spPr.find(qn("a:ln")), border["c"]["a"])
                if border["style"] in ("dashed", "dotted"):
                    shp.line.dash_style = MSO_LINE.DASH if border["style"] == "dashed" else MSO_LINE.ROUND_DOT
            else:
                shp.line.fill.background()
            if b.get("shadow"):
                s = b["shadow"]
                eff = shp._element.spPr.makeelement(qn("a:effectLst"), {})
                sh = eff.makeelement(qn("a:outerShdw"), {
                    "blurRad": str(int(s["blur"] * EMU)), "dist": str(int(math.hypot(s["x"], s["y"]) * EMU)),
                    "dir": str(int((math.degrees(math.atan2(s["y"], s["x"])) % 360) * 60000)), "algn": "ctr",
                    "rotWithShape": "0"})
                clr = sh.makeelement(qn("a:srgbClr"), {"val": s["c"]["hex"]})
                clr.append(clr.makeelement(qn("a:alpha"), {"val": str(int(s["c"]["a"] * 100000))}))
                sh.append(clr); eff.append(sh); shp._element.spPr.append(eff)
            if t:
                self.frame(shp.text_frame, t, [p - ins for p in t["pad"]])
            else:
                shp.text_frame.text = ""
        for k, s in enumerate(b.get("sides") or []):
            if s:
                self.side(slide, x, y, w, h, k, s)
        return shp

    def side(self, slide, x, y, w, h, k, s):
        """One border side as a line, centred where CSS draws it (inside the box edge)."""
        from pptx.util import Emu
        from pptx.enum.shapes import MSO_CONNECTOR
        from pptx.enum.dml import MSO_LINE
        from pptx.oxml.ns import qn
        o = s["w"] / 2
        x1, y1, x2, y2 = [(x, y + o, x + w, y + o), (x + w - o, y, x + w - o, y + h),
                          (x, y + h - o, x + w, y + h - o), (x + o, y, x + o, y + h)][k]
        ln = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Emu(int(x1 * EMU)), Emu(int(y1 * EMU)),
                                        Emu(int(x2 * EMU)), Emu(int(y2 * EMU)))
        _no_style(ln)
        ln.line.width = Emu(int(s["w"] * EMU)); ln.line.color.rgb = _rgb(s["c"])
        _alpha(ln._element.spPr.find(qn("a:ln")), s["c"]["a"])
        if s["style"] in ("dashed", "dotted"):
            ln.line.dash_style = MSO_LINE.DASH if s["style"] == "dashed" else MSO_LINE.ROUND_DOT

    def table(self, slide, t):
        from pptx.util import Emu
        from pptx.enum.text import MSO_ANCHOR
        from pptx.oxml.ns import qn
        rows = t["rows"]; ncols = max(len(r["cells"]) for r in rows)
        gf = slide.shapes.add_table(len(rows), ncols, Emu(int(t["x"] * EMU)), Emu(int(t["y"] * EMU)),
                                    Emu(int(t["w"] * EMU)), Emu(int(t["h"] * EMU)))
        tbl = gf.table
        tblPr = tbl._tbl.tblPr
        for attr in ("firstRow", "bandRow"):
            tblPr.attrib.pop(attr, None)
        sid = tblPr.find(qn("a:tableStyleId"))
        if sid is not None:
            tblPr.remove(sid)
        widths = t["cols"] + [t["w"] / ncols] * (ncols - len(t["cols"]))
        for k, wd in enumerate(widths[:ncols]):
            tbl.columns[k].width = Emu(int(wd * EMU))
        for ri, r in enumerate(rows):
            tbl.rows[ri].height = Emu(int(r["h"] * EMU))
            for ci in range(ncols):
                cell = tbl.cell(ri, ci)
                c = r["cells"][ci] if ci < len(r["cells"]) else None
                tcPr = cell._tc.get_or_add_tcPr()
                for ch in list(tcPr):
                    tcPr.remove(ch)
                sides = (c or {}).get("sides") or [None] * 4
                for tag, s in (("a:lnL", sides[3]), ("a:lnR", sides[1]), ("a:lnT", sides[0]), ("a:lnB", sides[2])):
                    ln = tcPr.makeelement(qn(tag), {"w": str(int(s["w"] * EMU)) if s else "0"})
                    if s:
                        sf = ln.makeelement(qn("a:solidFill"), {})
                        sf.append(sf.makeelement(qn("a:srgbClr"), {"val": blend(s["c"], self.bg)})); ln.append(sf)
                    else:
                        ln.append(ln.makeelement(qn("a:noFill"), {}))
                    tcPr.append(ln)
                if c and c.get("fill"):
                    sf = tcPr.makeelement(qn("a:solidFill"), {})
                    sf.append(sf.makeelement(qn("a:srgbClr"), {"val": c["fill"]["hex"]})); tcPr.append(sf)
                else:
                    tcPr.append(tcPr.makeelement(qn("a:noFill"), {}))
                if not c:
                    continue
                p = list(c["pad"]); p[0] = max(0.0, p[0] - lead_shift(c))
                cell.margin_top, cell.margin_right, cell.margin_bottom, cell.margin_left = (Emu(int(v * EMU)) for v in p)
                cell.vertical_anchor = {"middle": MSO_ANCHOR.MIDDLE, "bottom": MSO_ANCHOR.BOTTOM}.get(c.get("valign"), MSO_ANCHOR.TOP)
                cell.text_frame.word_wrap = True
                self.write_runs(cell.text_frame, c)

    def image(self, slide, it, tmp):
        from pptx.util import Emu
        src = it["src"]
        try:
            if src.startswith("file://"):
                path = urllib.request.url2pathname(src[7:])
            else:
                path = Path(tmp) / f"img-{abs(hash(src))}"
                with urllib.request.urlopen(src, timeout=20) as r:
                    path.write_bytes(r.read())
            slide.shapes.add_picture(str(path), Emu(int(it["x"] * EMU)), Emu(int(it["y"] * EMU)),
                                     Emu(int(it["w"] * EMU)), Emu(int(it["h"] * EMU)))
        except Exception as e:
            self.warnings.append(f"image {src[:80]} left out: {e}")


def new_presentation(brand):
    from pptx import Presentation
    from pptx.util import Emu
    prs = Presentation(); prs.slide_width = Emu(W * EMU); prs.slide_height = Emu(H * EMU)
    apply_theme(prs, brand)
    return prs


def _notes(slide, text):
    if text:
        slide.notes_slide.notes_text_frame.text = text


def write_design(geometry, notes, brand, out_file, fonts="brand"):
    from pptx.dml.color import RGBColor
    prs = new_presentation(brand); wr = Writer(brand, fonts)
    paper = next(c["value"] for c in brand["colors"] if c["role"] == "paper")
    with tempfile.TemporaryDirectory(prefix="raise-img-") as tmp:
        for g, note in zip(geometry, notes):
            s = prs.slides.add_slide(prs.slide_layouts[6])
            s.background.fill.solid()
            wr.bg = (g.get("bg") or {}).get("hex") or paper.lstrip("#").upper()
            s.background.fill.fore_color.rgb = RGBColor.from_string(wr.bg)
            for it in g["items"]:
                if it["type"] == "box":
                    wr.box(s, it)
                elif it["type"] == "text":
                    wr.text(s, it["text"])
                elif it["type"] == "table":
                    wr.table(s, it)
                elif it["type"] == "img":
                    wr.image(s, it, tmp)
            _notes(s, note)
    prs.save(out_file)
    return wr.warnings


def write_images(pngs, notes, brand, out_file):
    from pptx.util import Emu
    prs = new_presentation(brand)
    for png, note in zip(pngs, notes):
        s = prs.slides.add_slide(prs.slide_layouts[6])
        s.shapes.add_picture(str(png), 0, 0, Emu(W * EMU), Emu(H * EMU))
        _notes(s, note)
    prs.save(out_file)


# ---------------------------------------------------------------- fonts
def font_files(fonts_url, out_dir):
    """Download the brand's Google Fonts as TTF (one file per weight and style) for installing locally, so
    PowerPoint and LibreOffice draw the deck in the brand's type. Returns the files written."""
    req = urllib.request.Request(fonts_url, headers={"User-Agent": "Mozilla/4.0"})   # a plain client gets TTF
    with urllib.request.urlopen(req, timeout=30) as r:
        css = r.read().decode("utf8")
    out_dir = Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for block in re.findall(r"@font-face\s*{(.*?)}", css, re.S):
        fam = re.search(r"font-family:\s*'([^']+)'", block); wt = re.search(r"font-weight:\s*(\d+)", block)
        st = re.search(r"font-style:\s*(\w+)", block); url = re.search(r"url\((https://[^)]+\.ttf)\)", block)
        if not (fam and url):
            continue
        name = f"{fam.group(1).replace(' ', '')}-{wt.group(1) if wt else '400'}{'-italic' if st and st.group(1) == 'italic' else ''}.ttf"
        dest = out_dir / name
        if not dest.exists():
            with urllib.request.urlopen(url.group(1), timeout=30) as r:
                dest.write_bytes(r.read())
        written.append(dest)
    return written
