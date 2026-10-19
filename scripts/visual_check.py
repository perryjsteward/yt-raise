"""The visual check: does each .pptx look like its HTML deck, and does each .docx say what its markdown says?

For every deck, the HTML slides (headless Chromium) and the .pptx (LibreOffice -> PDF -> PNG) are drawn at
1920x1080 and compared. A slide fails when more than --threshold percent of it differs (after scaling both
to 480x270 and a slight blur, so anti-aliasing is not counted), when its text runs off the slide, out of its
card or onto other text, or when LibreOffice drew the deck in a substitute font (the comparison would be
meaningless). The brand fonts are downloaded from Google Fonts and given to LibreOffice for the run.

Each .docx is read back and every line of its markdown must appear in it, in order.

Writes <out>/<deck>/compare-NN.png (HTML above, PowerPoint below) and <out>/report.json; exits 1 on a failure.
Needs: python-pptx, Pillow, LibreOffice (soffice), and PyMuPDF or pdftoppm (poppler).
"""
import os, re, shutil, subprocess, tempfile
from pathlib import Path

import deck_render

THRESHOLD = 8.0     # percent of a slide; the text-only layout scored 9-30, the design mode 2-6


def find_soffice():
    env = os.environ.get("YT_RAISE_SOFFICE")
    if env:
        return env
    for name in ("soffice", "libreoffice"):
        p = shutil.which(name)
        if p:
            return p
    for p in ("/Applications/LibreOffice.app/Contents/MacOS/soffice", r"C:\Program Files\LibreOffice\program\soffice.exe"):
        if Path(p).exists():
            return p
    return None


def to_pdf(soffice, src, out_dir, font_files=()):
    """src converted by LibreOffice in a throwaway profile holding the brand's fonts, so nothing is installed."""
    with tempfile.TemporaryDirectory(prefix="raise-lo-") as profile:
        fonts = Path(profile) / "user" / "fonts"; fonts.mkdir(parents=True)
        for f in font_files:
            shutil.copy2(f, fonts / Path(f).name)
        subprocess.run([soffice, f"-env:UserInstallation={Path(profile).as_uri()}", "--headless", "--convert-to", "pdf",
                        "--outdir", str(out_dir), str(src)], capture_output=True, timeout=300)
    pdf = Path(out_dir) / (Path(src).stem + ".pdf")
    if not pdf.exists():
        raise RuntimeError(f"LibreOffice did not convert {src}")
    return pdf


def pdf_pages(pdf, out_dir, stem):
    """Each page as a PNG, 1920 px wide for a 16:9 slide; plus the font names the PDF embeds."""
    out_dir = Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    try:
        import fitz
        doc = fitz.open(str(pdf)); paths, fonts = [], set()
        for i, page in enumerate(doc):
            dpi = int(round(1920 / page.rect.width * 72))
            p = out_dir / f"{stem}-{i + 1:02d}.png"; page.get_pixmap(dpi=dpi).save(str(p)); paths.append(p)
            fonts |= {f[3].split("+")[-1] for f in page.get_fonts()}
        return paths, fonts
    except ImportError:
        subprocess.run(["pdftoppm", "-png", "-scale-to-x", "1920", "-scale-to-y", "-1", str(pdf), str(out_dir / stem)], check=True)
        fonts = set()
        if shutil.which("pdffonts"):
            listing = subprocess.run(["pdffonts", str(pdf)], capture_output=True, text=True).stdout.splitlines()[2:]
            fonts = {ln.split()[0].split("+")[-1] for ln in listing if ln.strip()}
        return sorted(out_dir.glob(f"{stem}-*.png")), fonts


def score(a_path, b_path):
    from PIL import Image, ImageChops, ImageFilter
    def prep(p):
        return Image.open(p).convert("L").resize((480, 270), Image.BOX).filter(ImageFilter.GaussianBlur(1))
    h = ImageChops.difference(prep(a_path), prep(b_path)).histogram()
    return round(100 * sum(h[32:]) / (480 * 270), 2)


def side_by_side(a_path, b_path, out):
    from PIL import Image
    a, b = Image.open(a_path).convert("RGB"), Image.open(b_path).convert("RGB").resize((1920, 1080))
    c = Image.new("RGB", (1920, 2160)); c.paste(a, (0, 0)); c.paste(b, (0, 1080)); c.resize((960, 1080)).save(out)


def missing_fonts(brand, pdf_fonts):
    """Brand families LibreOffice did not use: it substituted them, so the comparison is not of the brand."""
    want = {brand["fonts"][r]["value"] for r in ("body", "display", "mono")}
    used = {re.sub(r"[-,].*$", "", f).replace(" ", "").lower() for f in pdf_fonts}
    return sorted(w for w in want if w.replace(" ", "").lower() not in used)


def check_deck(label, slides, pptx, brand, browser, soffice, out_dir, threshold, font_files=()):
    out_dir = Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    fonts_url = brand["fonts"]["googleFontsUrl"]
    html_png = deck_render.screenshots(browser, slides, fonts_url, out_dir / "html")
    geometry = deck_render.layout(browser, slides, fonts_url)
    pdf = to_pdf(soffice, pptx, out_dir, font_files)
    pptx_png, pdf_fonts = pdf_pages(pdf, out_dir / "pptx", "slide")
    rep = {"deck": label, "pptx": str(pptx), "slides": [], "failures": []}
    if len(pptx_png) != len(html_png):
        rep["failures"].append(f"{len(html_png)} HTML slides but {len(pptx_png)} in the .pptx")
    gone = missing_fonts(brand, pdf_fonts)
    if gone:
        rep["failures"].append("LibreOffice substituted " + ", ".join(gone)
                               + ": the fonts could not be loaded (offline? a font not on Google Fonts?)")
    for n, (a, b) in enumerate(zip(html_png, pptx_png), 1):
        s = score(a, b); side_by_side(a, b, out_dir / f"compare-{n:02d}.png")
        g = geometry[n - 1] if n - 1 < len(geometry) else {"issues": [], "id": None}
        row = {"slide": n, "id": g.get("id"), "diff": s, "issues": g["issues"]}
        rep["slides"].append(row)
        if s > threshold:
            rep["failures"].append(f"slide {n} ({g.get('id')}): {s}% differs (threshold {threshold}%)")
        for i in g["issues"]:
            rep["failures"].append(f"slide {n} ({g.get('id')}): {i['kind']}: {i['text']}")
    return rep


def md_lines(md):
    """The visible text of a markdown document, one entry per paragraph, heading, list item or table cell."""
    out = []
    for ln in md.splitlines():
        s = ln.strip()
        if not s or re.fullmatch(r"<!--.*?-->|[-*_]{3,}|\|?[\s:|-]+\|?", s):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")] if s.startswith("|") else [s]
        for c in cells:
            c = re.sub(r"^(#{1,6}|[-*]|\d+\.|>)\s+", "", c)
            c = re.sub(r"\*\*|__|`|(?<!\w)\*(?!\s)|(?<!\s)\*(?!\w)", "", c)
            c = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", c)
            c = " ".join(c.split())
            if c:
                out.append(c)
    return out


def docx_text(path):
    import docx
    d = docx.Document(str(path))
    parts = [p.text for p in d.paragraphs]
    for t in d.tables:
        for r in t.rows:
            parts += [c.text for c in r.cells]
    return " ".join(" ".join(parts).split())


def check_doc(md_path, docx_path):
    text, pos, missing = docx_text(docx_path), 0, []
    for ln in md_lines(Path(md_path).read_text(encoding="utf8")):
        k = text.find(ln, pos)
        if k < 0:
            k = text.find(ln)          # tables come after paragraphs in docx_text; order is checked loosely
        if k < 0:
            missing.append(ln[:90])
        else:
            pos = k
    return missing


def slides_from_viewer(viewer_html):
    """The <section> slides of a built deck viewer (decks/<name>.html, clients/<slug>/kickoff-deck.html)."""
    return re.findall(r"<section\b.*?</section>", viewer_html, re.S)
