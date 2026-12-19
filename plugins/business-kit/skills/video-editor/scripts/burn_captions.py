#!/usr/bin/env python3
"""Burn Hebrew captions (from an .srt) onto a video as a white pill with dark text.

Why not ffmpeg's subtitles filter: many ffmpeg builds (including Homebrew's)
ship without it, and Hebrew needs right-to-left shaping. Here Pillow draws
each cue as a transparent PNG in correct visual order, and ffmpeg overlays
them in one pass. Needs only: ffmpeg, Python 3, Pillow.

Usage: burn_captions.py in.mp4 captions.srt out.mp4 [--y 0.5] [--color 1F1A17] [--bg FFFFFF]
       burn_captions.py --preview captions.srt frame.png   (one cue, for a quick look)
"""
import argparse
import os
import re
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFont, features

FONT = os.path.join(os.path.dirname(__file__), "..", "assets", "fonts", "Rubik.ttf")
SAFE_X = (140 / 1080, 940 / 1080)  # Instagram crops the sides on tall phones
RTL = re.compile(r"[\u0590-\u05FF\uFB1D-\uFB4F]")
LTR = re.compile(r"[A-Za-z0-9]")
MIRROR = str.maketrans("()[]{}<>", ")(][}{><")


def visual_order(text):
    """Logical Hebrew text -> left-to-right drawing order (enough for short captions).

    Runs of Latin letters/digits keep their own order; everything else flows RTL.
    Used only when Pillow lacks libraqm (it usually does on macOS)."""
    if features.check("raqm"):
        return text
    strong = [True if LTR.match(c) else (False if RTL.match(c) else None) for c in text]
    kinds = []
    for i, k in enumerate(strong):
        if k is None and text[i] == "%" and i and text[i - 1].isdigit():
            k = True  # 10% stays one number
        if k is None:  # neutral: LTR only when both neighbours (nearest strong chars) are LTR
            prev = next((strong[j] for j in range(i - 1, -1, -1) if strong[j] is not None), False)
            nxt = next((strong[j] for j in range(i + 1, len(text)) if strong[j] is not None), False)
            k = prev is True and nxt is True
        kinds.append(k)
    runs = []
    for ch, k in zip(text, kinds):
        if runs and runs[-1][1] == k:
            runs[-1][0] += ch
        else:
            runs.append([ch, k])
    out = [txt if is_ltr else txt[::-1].translate(MIRROR) for txt, is_ltr in reversed(runs)]
    return "".join(out)


def parse_srt(path):
    with open(path, encoding="utf-8-sig") as f:
        blocks = re.split(r"\n\s*\n", f.read().strip())
    cues = []
    for b in blocks:
        lines = b.strip().splitlines()
        m = next((re.match(r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)", l) for l in lines if "-->" in l), None)
        if not m:
            continue
        g = [int(x) for x in m.groups()]
        start = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000
        end = g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000
        text = " ".join(l for l in lines[lines.index(next(l for l in lines if "-->" in l)) + 1:]).strip()
        if text and end > start:
            cues.append((start, end, text))
    if not cues:
        sys.exit("no cues found in " + path)
    return cues


def hexcolor(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def render_cue(text, W, H, y_frac, fg, bg):
    size = round(W * 0.06)
    font = ImageFont.truetype(FONT, size)
    try:
        font.set_variation_by_name("ExtraBold")
    except Exception:
        pass
    max_w = (SAFE_X[1] - SAFE_X[0]) * W
    vis = visual_order(text)
    while font.getlength(vis) > max_w - size and size > 20:
        size -= 2
        font = ImageFont.truetype(FONT, size)
        try:
            font.set_variation_by_name("ExtraBold")
        except Exception:
            pass
    tw = font.getlength(vis)
    pad_x, pad_y = size * 0.6, size * 0.35
    asc, desc = font.getmetrics()
    box_w, box_h = tw + 2 * pad_x, asc + desc + 2 * pad_y
    x0 = (W - box_w) / 2
    y0 = H * y_frac - box_h / 2
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x0, y0, x0 + box_w, y0 + box_h], radius=box_h * 0.28, fill=bg + (255,))
    kw = {"direction": "rtl"} if features.check("raqm") else {}
    d.text((x0 + pad_x, y0 + pad_y), vis, font=font, fill=fg + (255,), **kw)
    return img


def probe_size(video):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=width,height", "-of", "csv=p=0:s=x", video], capture_output=True, text=True, check=True)
    w, h = r.stdout.strip().split("x")[:2]
    return int(w), int(h)


def burn(video, srt, out, y_frac, fg, bg):
    W, H = probe_size(video)
    cues = parse_srt(srt)
    tmp = tempfile.mkdtemp(prefix="captions-")
    inputs, chain, last = [], [], "[0:v]"
    for i, (s, e, text) in enumerate(cues):
        p = os.path.join(tmp, f"c{i:04}.png")
        render_cue(text, W, H, y_frac, fg, bg).save(p)
        inputs += ["-i", p]
        label = f"[o{i}]"
        chain.append(f"{last}[{i + 1}:v]overlay=0:0:enable='between(t,{s:.3f},{e - 0.001:.3f})'{label}")
        last = label
    script = os.path.join(tmp, "filter.txt")
    with open(script, "w") as f:
        f.write(";".join(chain))
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", video] + inputs + [
        "-filter_complex_script", script, "-map", last, "-map", "0:a?", "-c:v", "libx264", "-crf", "18",
        "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    print(f"{len(cues)} captions -> {out}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("args", nargs="+")
    ap.add_argument("--y", type=float, default=0.5, help="vertical centre of the pill, 0-1 (0.5 = middle)")
    ap.add_argument("--color", default="1F1A17")
    ap.add_argument("--bg", default="FFFFFF")
    ap.add_argument("--preview", action="store_true")
    a = ap.parse_args()
    fg, bg = hexcolor(a.color), hexcolor(a.bg)
    if a.preview:
        srt, png = a.args
        s, e, text = parse_srt(srt)[0]
        canvas = Image.new("RGBA", (1080, 1920), (90, 90, 90, 255))
        canvas.alpha_composite(render_cue(text, 1080, 1920, a.y, fg, bg))
        canvas.convert("RGB").save(png)
        print("preview ->", png)
        return
    video, srt, out = a.args
    burn(video, srt, out, a.y, fg, bg)


if __name__ == "__main__":
    main()
