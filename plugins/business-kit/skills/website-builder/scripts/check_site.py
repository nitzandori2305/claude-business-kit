#!/usr/bin/env python3
"""Static QA gate for a small Hebrew static site. Standard library only.

Usage:
    python3 check_site.py <site-folder>              # full gate (exit 1 on any error)
    python3 check_site.py <site-folder> --template   # skip placeholder/missing-image checks

Prints ERROR / WARN lines. Errors block publishing; warnings are shown to the
owner only if they matter. A check that cannot run prints "NOT MEASURED", never
silently passes.
"""
from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlparse

LEGAL_PAGES = {"privacy": "privacy", "accessibility": "accessibility", "terms": "terms"}
ALLOWED_FORM_FIELDS = re.compile(r"name|phone|tel|email|message|consent|workshop", re.I)
TRACKERS = re.compile(r"googletagmanager|gtag\(|google-analytics|fbq\(|connect\.facebook|hotjar|clarity\.ms|document\.cookie")
CLICHES = [
    "בואו נצלול", "הפתרון המושלם", "לרמה הבאה", "בעולם של היום", "פשוט, מהיר ויעיל",
    "חוויה בלתי נשכחת", "מסע מרתק", "לא רק", "גלו את", "הצטרפו למסע",
]
EMOJI = re.compile("[\U0001F300-\U0001FAFF\U0001F000-\U0001F0FF\u2600-\u26FF\u2700-\u27BF]\ufe0f?")
ALLOWED_SYMBOLS = set("★☎✓")
PLACEHOLDER = re.compile(r"\{\{[^}]*\}\}|\[להשלים[^\]]*\]")
INTERACTIVE = re.compile(r"btn|cta|button|chip|tag|badge|pill|link|a:hover|a\b", re.I)
PILL_EXEMPT = re.compile(r"whatsapp|wa-|float|fab|avatar|logo|dot", re.I)


@dataclass
class Report:
    errors: list[str] = field(default_factory=list)
    warns: list[str] = field(default_factory=list)

    def err(self, where: str, msg: str) -> None:
        self.errors.append(f"ERROR {where}: {msg}")

    def warn(self, where: str, msg: str) -> None:
        self.warns.append(f"WARN  {where}: {msg}")


class PageParser(HTMLParser):
    """Collects the tags the checks need, plus visible text."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.tags: list[tuple[str, dict[str, str]]] = []
        self.text: list[str] = []
        self.h1 = 0
        self._skip = 0
        self.title = ""
        self._in_title = False
        self.buttons: list[tuple[dict[str, str], str]] = []
        self._button: tuple[dict[str, str], list[str]] | None = None

    def handle_starttag(self, tag, attrs):
        a = {k: (v or "") for k, v in attrs}
        self.tags.append((tag, a))
        if tag in ("script", "style"):
            self._skip += 1
        if tag == "h1":
            self.h1 += 1
        if tag == "title":
            self._in_title = True
        if tag == "button" or (tag == "a" and "btn" in a.get("class", "")):
            self._button = (a, [])

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self._skip:
            self._skip -= 1
        if tag == "title":
            self._in_title = False
        if tag in ("button", "a") and self._button:
            attrs, parts = self._button
            self.buttons.append((attrs, "".join(parts).strip()))
            self._button = None

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        if not self._skip:
            self.text.append(data)
            if self._button:
                self._button[1].append(data)


def strip_comments(html: str) -> str:
    return re.sub(r"<!--.*?-->", "", html, flags=re.S)


def find_page(site: Path, stem: str) -> Path | None:
    hits = sorted(site.glob(f"{stem}*.html"))
    return hits[0] if hits else None


def check_legal(site: Path, template: bool, r: Report) -> None:
    if not (site / "404.html").exists():
        r.err("site", "missing 404.html (Vercel would show an English error page)")
    for key, stem in LEGAL_PAGES.items():
        page = find_page(site, stem)
        if not page:
            r.err("site", f"missing {stem}.html")
            continue
        text = page.read_text(encoding="utf-8")
        if template:
            text = PLACEHOLDER.sub("עוסק פטור 000000000 ביטול", text)
        if key == "privacy":
            if not re.search(r"מחיק|למחוק|הסר|להסיר", text):
                r.err(page.name, "privacy must state the right to deletion")
            if not re.search(r"צד שלישי|צדדים שלישיים", text):
                r.err(page.name, "privacy must address third parties")
        if key == "accessibility":
            if not re.search(r"5568|WCAG", text):
                r.err(page.name, "accessibility statement must cite IS 5568 / WCAG")
            if "רכז" not in text or not re.search(r"tel:|mailto:", text):
                r.err(page.name, "accessibility statement needs a coordinator with phone/email links")
        if key == "terms":
            if not (re.search(r'עוסק פטור|עוסק מורשה|ח\.פ|ע\.מ|בע"מ', text) and re.search(r"\d{8,}", text)):
                r.err(page.name, "terms must state business type and number")
            if not re.search(r"ביטול|החזר", text):
                r.err(page.name, "terms must include a cancellation/refund clause")
            if not re.search(r"tel:|mailto:", text):
                r.err(page.name, "terms must include tel:/mailto: contact")


def resolve_internal(site: Path, href: str) -> bool:
    path = unquote(urlparse(href).path)
    if not path or path == "/":
        return (site / "index.html").exists()
    rel = path.lstrip("/")
    candidates = [site / rel, site / f"{rel}.html", site / rel / "index.html"]
    return any(c.exists() for c in candidates)


def check_page(site: Path, page: Path, template: bool, r: Report) -> None:
    raw = page.read_text(encoding="utf-8")
    html = strip_comments(raw)
    p = PageParser()
    p.feed(html)
    name = page.name
    is_404 = name == "404.html"

    root = next((a for t, a in p.tags if t == "html"), {})
    if root.get("lang") != "he" or root.get("dir") != "rtl":
        r.err(name, '<html> must have lang="he" dir="rtl"')
    if not any(t == "meta" and a.get("name") == "viewport" for t, a in p.tags):
        r.err(name, "missing <meta name=viewport>")
    if not p.title.strip():
        r.err(name, "missing <title>")
    if not any(t == "meta" and a.get("name") == "description" for t, a in p.tags):
        r.warn(name, "missing meta description")
    if p.h1 != 1:
        r.err(name, f"needs exactly one <h1> (found {p.h1})")
    if not any(t == "a" and a.get("class") == "skip" for t, a in p.tags):
        r.warn(name, "no skip-to-content link")

    hrefs = [a.get("href", "") for t, a in p.tags if t == "a"]
    if not is_404:
        for stem in LEGAL_PAGES.values():
            if not any(stem in h for h in hrefs):
                r.err(name, f"footer must link to {stem}")

    if not template:
        for m in set(PLACEHOLDER.findall(raw)):
            r.err(name, f"unfilled placeholder: {m[:60]}")

    # links and assets
    for t, a in p.tags:
        for attr in ("href", "src"):
            url = a.get(attr, "")
            if not url or url.startswith(("#", "mailto:", "tel:", "data:", "{{")):
                continue
            parsed = urlparse(url)
            if parsed.scheme in ("http", "https"):
                is_asset = t in ("script", "iframe") or (t == "link" and a.get("rel") in ("stylesheet", "preload"))
                if is_asset:
                    r.err(name, f"third-party resource {parsed.netloc} — breaks the privacy promise (self-host it)")
                continue
            if t == "a" and url.startswith("wa.me"):
                r.err(name, "WhatsApp link must start with https://")
            if template and t == "img":
                continue
            if not resolve_internal(site, url):
                r.err(name, f"broken internal {attr}: {url}")
        if t == "a" and "wa.me/" in a.get("href", ""):
            num = re.search(r"wa\.me/([^?\"]*)", a["href"])
            if num and not template and not re.fullmatch(r"9725\d{8}|972\d{8,9}", num.group(1)):
                r.err(name, f"WhatsApp number must be 972 + number without leading 0: {num.group(1)}")

    # images
    alts: dict[str, int] = {}
    for t, a in p.tags:
        if t == "img":
            if "alt" not in a:
                r.err(name, f"<img src={a.get('src')}> has no alt")
            elif a["alt"].strip():
                alts[a["alt"]] = alts.get(a["alt"], 0) + 1
            if not (a.get("width") and a.get("height")):
                r.warn(name, f"<img src={a.get('src')}> missing width/height (layout shift)")
    for alt, n in alts.items():
        if n >= 3 and not PLACEHOLDER.search(alt):
            r.err(name, f'same alt "{alt[:40]}" on {n} images')

    for attrs, label in p.buttons:
        if not (label or attrs.get("aria-label") or attrs.get("title")):
            r.err(name, "button/link-button without text or aria-label")

    # forms
    for fm in re.finditer(r"<form\b.*?</form>", html, flags=re.S):
        block = fm.group(0)
        cb = re.search(r'<input[^>]*type="checkbox"[^>]*required[^>]*>', block)
        if not cb or not re.search(r"פרטיות|תקנון|תנאי", block[cb.end(): cb.end() + 400]):
            r.err(name, "form needs a required, unchecked consent checkbox linked to the privacy page")
        if cb and "checked" in cb.group(0):
            r.err(name, "consent checkbox must not be pre-checked")
        for fld in re.finditer(r'<(?:input|select|textarea)[^>]*\brequired\b[^>]*>', block):
            nm = re.search(r'name="([^"]+)"', fld.group(0))
            if nm and not ALLOWED_FORM_FIELDS.search(nm.group(1)):
                r.err(name, f"required field '{nm.group(1)}' = excess data collection")
        for fld in re.finditer(r"<(input|select|textarea)\b[^>]*>", block):
            tag = fld.group(0)
            if 'type="hidden"' in tag or 'type="submit"' in tag:
                continue
            fid = re.search(r'id="([^"]+)"', tag)
            if not fid or f'for="{fid.group(1)}"' not in block:
                r.err(name, "every form field needs a <label for>")

    if TRACKERS.search(html) and not re.search(r'(id|class)="[^"]*(cookie|consent)', html):
        r.err(name, "tracking script without a consent banner")

    for blk in re.finditer(r"<(blockquote|figure|cite|figcaption)\b.*?</\1>", html, flags=re.S):
        if "גוגל" in blk.group(0) and not re.search(r"maps\.google|google\.com/maps|maps\.app\.goo\.gl|g\.page", blk.group(0)):
            r.err(name, 'review attributed to Google without a link to the Google profile')

    visible = " ".join(p.text)
    for ch in EMOJI.findall(visible):
        if ch[0] not in ALLOWED_SYMBOLS:
            r.err(name, f"emoji in visible text ({ch}) — reads as AI template")
            break
    for c in CLICHES:
        if c in visible:
            r.warn(name, f'cliché "{c}" — replace with a specific fact')

    # phone numbers / hour ranges need dir=ltr
    for m in re.finditer(r">([^<>]*\d{2,3}-\d{3,4}-?\d{3,4}[^<>]*)<", html):
        before = html[max(0, m.start() - 120): m.start()]
        if 'dir="ltr"' not in before and "<bdi" not in before and "tel:" not in before[-40:]:
            r.warn(name, f'phone/range "{m.group(1).strip()[:30]}" not wrapped in dir="ltr"')


def css_sources(site: Path) -> list[tuple[str, str]]:
    out = [(c.relative_to(site).as_posix(), c.read_text(encoding="utf-8")) for c in site.rglob("*.css")]
    for h in site.glob("*.html"):
        for i, s in enumerate(re.findall(r"<style[^>]*>(.*?)</style>", h.read_text(encoding="utf-8"), flags=re.S)):
            out.append((f"{h.name}<style#{i}>", s))
    return out


def check_css(site: Path, r: Report) -> None:
    gradients = 0
    for where, css in css_sources(site):
        css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
        for rule in re.finditer(r"([^{}]+)\{([^{}]*)\}", css):
            sel, body = rule.group(1).strip(), rule.group(2)
            rad = re.search(r"border-radius\s*:\s*([^;]+)", body)
            if rad and INTERACTIVE.search(sel) and not PILL_EXEMPT.search(sel):
                vals = rad.group(1).split()
                if vals and all(v == "50%" or (v.endswith("px") and float(v[:-2] or 0) >= 100) for v in vals):
                    r.err(where, f"pill-shaped button ({sel}) — strongest 'AI template' tell")
            sh = re.search(r"box-shadow\s*:\s*([^;]+)", body)
            if sh and INTERACTIVE.search(sel) and "inset" not in sh.group(1):
                lens = re.findall(r"(-?\d+(?:\.\d+)?)px", sh.group(1))
                if len(lens) >= 3 and float(lens[2]) >= 24:
                    r.err(where, f"wide glowing hover shadow on {sel}")
            if "backdrop-filter" in body and INTERACTIVE.search(sel) and not re.search(r"header|nav|footer|overlay|modal", sel):
                r.warn(where, f"glass effect on interactive element {sel}")
            if re.search(r"scroll-snap-type", body) and re.search(r"\b(html|body)\b", sel):
                r.err(where, "scroll-snap on page — visitors feel the site won't let them scroll")
            if re.search(r"(?<![-\w])(left|right)\s*:\s*-\d{3,}px", body):
                r.err(where, f"negative left/right offset in {sel} — pushes RTL page sideways; use clip-path")
        for kf in re.findall(r"@keyframes\s+([\w-]+)", css):
            if re.search(r"sparkle|twinkle|particle|float|glow|shimmer|orb", kf):
                r.err(where, f"decorative animation @keyframes {kf}")
        gradients += len(re.findall(r"(?:linear|radial)-gradient", css))
        if "prefers-reduced-motion" not in css and ("transition" in css or "animation" in css) and where.endswith(".css"):
            r.err(where, "animations without a prefers-reduced-motion rule")
    if gradients > 6:
        r.warn("css", f"{gradients} gradients — keep backgrounds flat")
    for js in site.rglob("*.js"):
        t = js.read_text(encoding="utf-8")
        if "mousemove" in t and re.search(r"transform|\.left|\.top", t):
            r.err(js.name, "cursor-follow effect")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("site")
    ap.add_argument("--template", action="store_true", help="skip placeholder and image-file checks")
    args = ap.parse_args()
    site = Path(args.site)
    if not (site / "index.html").exists():
        print(f"NOT MEASURED: {site}/index.html not found")
        return 2
    r = Report()
    check_legal(site, args.template, r)
    for page in sorted(site.glob("*.html")):
        check_page(site, page, args.template, r)
    check_css(site, r)
    for line in r.errors + r.warns:
        print(line)
    print(f"\n{len(r.errors)} errors, {len(r.warns)} warnings")
    return 1 if r.errors else 0


if __name__ == "__main__":
    sys.exit(main())
