#!/usr/bin/env python3
"""Group word-level timestamps into short Hebrew caption cues and write SRT.

Input: whisper JSON (openai-whisper / mlx-whisper: segments[].words[]) or a
plain list of {"word","start","end"} (what cut_video.py writes).
Output: an .srt that CapCut and most editors can import, and that
burn_captions.py can draw onto the video.

Rules (from real reels): 1-4 words, <= 18 characters, 0.3-1.2 s per cue,
close a cue on punctuation, no gap between cues shorter than a frame.
"""
import argparse
import json
import sys

MAX_WORDS = 4
MAX_CHARS = 18
MIN_DUR = 0.3
MAX_DUR = 1.2
FPS = 30
PUNCT_END = (",", ".", "?", "!", ":", ";")


def load_words(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, dict):
        words = [w for seg in data.get("segments", []) for w in seg.get("words", [])]
    else:
        words = data
    out = []
    for w in words:
        raw = str(w.get("word", ""))
        text = raw.strip()
        if not text or w.get("start") is None or w.get("end") is None:
            continue
        # whisper splits "ב-8" into " ב" + "-8": a token with no leading space belongs to the previous word
        if out and raw[:1] not in (" ", ""):
            out[-1]["word"] += text
            out[-1]["end"] = float(w["end"])
            continue
        out.append({"word": text, "start": float(w["start"]), "end": float(w["end"])})
    if not out:
        sys.exit("no words with timestamps found — run whisper with word timestamps on")
    return out


def group(words):
    cues, cur = [], []
    for w in words:
        if cur:
            text = " ".join(x["word"] for x in cur + [w])
            too_long = len(cur) >= MAX_WORDS or len(text) > MAX_CHARS
            too_slow = w["end"] - cur[0]["start"] > MAX_DUR
            if too_long or too_slow:
                cues.append(cur)
                cur = []
        cur.append(w)
        if cur[-1]["word"].endswith(PUNCT_END) and len(cur) >= 2:
            cues.append(cur)
            cur = []
    if cur:
        cues.append(cur)
    return [{"start": c[0]["start"], "end": c[-1]["end"], "text": " ".join(x["word"] for x in c)} for c in cues]


def snap(t):
    return round(t * FPS) / FPS


def fix_timing(cues):
    """Snap to frames, enforce min length, and close small gaps so captions never blink."""
    for i, c in enumerate(cues):
        c["start"], c["end"] = snap(c["start"]), snap(c["end"])
        if c["end"] - c["start"] < MIN_DUR:
            c["end"] = c["start"] + MIN_DUR
        if i + 1 < len(cues):
            nxt = snap(cues[i + 1]["start"])
            if nxt - c["end"] < 0.25:  # short pause: hold the cue until the next one
                c["end"] = nxt
            c["end"] = min(c["end"], nxt)
    return cues


def ts(t):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def to_srt(cues):
    return "\n".join(f"{i}\n{ts(c['start'])} --> {ts(c['end'])}\n{c['text']}\n" for i, c in enumerate(cues, 1))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("words_json")
    ap.add_argument("out_srt")
    a = ap.parse_args()
    cues = fix_timing(group(load_words(a.words_json)))
    with open(a.out_srt, "w", encoding="utf-8") as f:
        f.write(to_srt(cues))
    print(f"{len(cues)} cues -> {a.out_srt}")


if __name__ == "__main__":
    main()
