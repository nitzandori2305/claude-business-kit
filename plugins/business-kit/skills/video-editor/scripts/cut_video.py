#!/usr/bin/env python3
"""Cut a video down to the segments to keep, in ONE ffmpeg pass, and remap word times.

keep.json: [[start, end], ...] in seconds of the ORIGINAL file (Claude builds it
from the transcript + silencedetect, and shows it to her before cutting).
If --words is given (whisper JSON of the original), writes <out>.words.json with
times recomputed for the cut file. Never re-transcribe a cut file: whisper
invents words at the joins.
"""
import argparse
import json
import subprocess
import sys

FADE = 0.03  # seconds; stops clicks at each join


def has_audio(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries",
                        "stream=index", "-of", "csv=p=0", path], capture_output=True, text=True)
    return bool(r.stdout.strip())


def build_filter(segs, audio):
    parts, labels = [], []
    for i, (s, e) in enumerate(segs):
        parts.append(f"[0:v]trim=start={s:.3f}:end={e:.3f},setpts=PTS-STARTPTS[v{i}]")
        labels.append(f"[v{i}]")
        if audio:
            d = e - s
            fo = max(d - FADE, 0)
            parts.append(f"[0:a]atrim=start={s:.3f}:end={e:.3f},asetpts=PTS-STARTPTS,"
                         f"afade=t=in:d={FADE},afade=t=out:st={fo:.3f}:d={FADE}[a{i}]")
            labels.append(f"[a{i}]")
    n = len(segs)
    parts.append("".join(labels) + f"concat=n={n}:v=1:a={1 if audio else 0}[v]" + ("[a]" if audio else ""))
    return ";".join(parts)


def remap_words(words_path, segs):
    with open(words_path, encoding="utf-8") as f:
        data = json.load(f)
    words = [w for seg in data.get("segments", []) for w in seg.get("words", [])] if isinstance(data, dict) else data
    out, offset, last_idx = [], 0.0, None
    for s, e in segs:
        for i, w in enumerate(words):
            mid = (float(w["start"]) + float(w["end"])) / 2
            if not s <= mid < e:
                continue
            raw = str(w["word"])
            t0 = round(max(float(w["start"]), s) - s + offset, 3)
            t1 = round(min(float(w["end"]), e) - s + offset, 3)
            # glue only a token that directly follows its kept neighbour ("ב" + "-8")
            if out and raw[:1] not in (" ", "") and last_idx == i - 1:
                out[-1]["word"] += raw.strip()
                out[-1]["end"] = t1
            else:
                out.append({"word": " " + raw.strip(), "start": t0, "end": t1})  # leading space = new word
            last_idx = i
        offset += e - s
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("video")
    ap.add_argument("keep_json")
    ap.add_argument("out")
    ap.add_argument("--words", help="whisper JSON of the original, to remap")
    a = ap.parse_args()
    with open(a.keep_json, encoding="utf-8") as f:
        segs = [(float(s), float(e)) for s, e in json.load(f)]
    if not segs or any(e <= s for s, e in segs):
        sys.exit("keep.json must be a non-empty list of [start, end] with end > start")
    audio = has_audio(a.video)
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", a.video, "-filter_complex", build_filter(segs, audio),
           "-map", "[v]", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p"]
    if audio:
        cmd += ["-map", "[a]", "-c:a", "aac", "-b:a", "192k", "-ar", "48000"]
    subprocess.run(cmd + ["-movflags", "+faststart", a.out], check=True)
    if a.words:
        out_words = a.out.rsplit(".", 1)[0] + ".words.json"
        with open(out_words, "w", encoding="utf-8") as f:
            json.dump(remap_words(a.words, segs), f, ensure_ascii=False, indent=1)
        print("words ->", out_words)
    print(f"{len(segs)} segments, {sum(e - s for s, e in segs):.2f}s -> {a.out}")


if __name__ == "__main__":
    main()
