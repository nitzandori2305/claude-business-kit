#!/usr/bin/env python3
"""Bundle one page of the site into a single self-contained HTML file for preview.

Inlines the stylesheet, scripts, fonts and images (as data: URIs) so the page
can be shown as one file: an artifact in claude.ai chat, or a file she opens.

Usage:
    python3 build_preview.py <site-folder> [page.html] [-o preview.html]
"""
from __future__ import annotations

import argparse
import base64
import mimetypes
import re
import sys
from pathlib import Path

MAX_IMAGE_BYTES = 600_000  # bigger images make the preview too heavy to show


def data_uri(path: Path) -> str:
    mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    if path.suffix == ".woff2":
        mime = "font/woff2"
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode()}"


def local(site: Path, ref: str, base: Path) -> Path | None:
    if ref.startswith(("http:", "https:", "data:", "#", "mailto:", "tel:")):
        return None
    p = (site / ref.lstrip("/")) if ref.startswith("/") else (base / ref)
    return p if p.is_file() else None


def inline_css(site: Path, css_path: Path) -> str:
    css = css_path.read_text(encoding="utf-8")

    def repl(m: re.Match) -> str:
        target = local(site, m.group(2), css_path.parent)
        return f'url("{data_uri(target)}")' if target else m.group(0)

    return re.sub(r"url\((['\"]?)([^)'\"]+)\1\)", repl, css)


def build(site: Path, page: str) -> tuple[str, list[str]]:
    html = (site / page).read_text(encoding="utf-8")
    notes: list[str] = []

    def link_repl(m: re.Match) -> str:
        target = local(site, m.group(1), site)
        return f"<style>{inline_css(site, target)}</style>" if target else m.group(0)

    html = re.sub(r'<link[^>]*rel="stylesheet"[^>]*href="([^"]+)"[^>]*>', link_repl, html)
    html = re.sub(r'<link[^>]*rel="preload"[^>]*>', "", html)

    def script_repl(m: re.Match) -> str:
        target = local(site, m.group(1), site)
        return f"<script>{target.read_text(encoding='utf-8')}</script>" if target else m.group(0)

    html = re.sub(r'<script[^>]*src="([^"]+)"[^>]*></script>', script_repl, html)

    def img_repl(m: re.Match) -> str:
        target = local(site, m.group(2), site)
        if not target:
            notes.append(f"missing image: {m.group(2)}")
            return m.group(0)
        if target.stat().st_size > MAX_IMAGE_BYTES:
            notes.append(f"image over {MAX_IMAGE_BYTES // 1000}KB, shrink it: {target.name}")
        return f'{m.group(1)}"{data_uri(target)}"'

    html = re.sub(r'(<img[^>]*\bsrc=)"([^"]+)"', img_repl, html)
    html = re.sub(r'<link[^>]*rel="icon"[^>]*>', "", html)
    return html, notes


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("site")
    ap.add_argument("page", nargs="?", default="index.html")
    ap.add_argument("-o", "--out", default=None)
    args = ap.parse_args()
    site = Path(args.site)
    if not (site / args.page).exists():
        print(f"not found: {site / args.page}")
        return 2
    html, notes = build(site, args.page)
    out = Path(args.out) if args.out else site.parent / f"preview-{Path(args.page).stem}.html"
    out.write_text(html, encoding="utf-8")
    print(f"wrote {out} ({out.stat().st_size // 1000}KB)")
    for n in notes:
        print("NOTE", n)
    return 0


if __name__ == "__main__":
    sys.exit(main())
