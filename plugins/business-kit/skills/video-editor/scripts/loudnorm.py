#!/usr/bin/env python3
"""Even, social-ready sound: two-pass loudnorm to -14 LUFS, true peak <= -1 dB.

One pass works in 'dynamic' mode and pumps the level through the video, so
always two. The picture is copied, not re-encoded.
Usage: loudnorm.py in.mp4 out.mp4
"""
import json
import re
import subprocess
import sys

TARGET = "I=-14:TP=-1:LRA=11"


def measure(path, extra=""):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", f"loudnorm={TARGET}{extra}:print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True)
    m = re.findall(r"\{[^{}]*\}", r.stderr)
    if not m:
        sys.exit("could not measure loudness (does the file have sound?)\n" + r.stderr[-500:])
    return json.loads(m[-1])


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    src, out = sys.argv[1:]
    m = measure(src)
    print(f"before: {m['input_i']} LUFS, peak {m['input_tp']} dB")
    p = (f":measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
         f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-af", f"loudnorm={TARGET}{p}", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", out], check=True)
    after = measure(out)
    print(f"after:  {after['input_i']} LUFS, peak {after['input_tp']} dB")
    if abs(float(after["input_i"]) + 14) > 1.0:
        print("note: could not reach -14 without clipping peaks (very quiet/peaky source). "
              "It is still safe; mention it if she says it's quiet.")


if __name__ == "__main__":
    main()
