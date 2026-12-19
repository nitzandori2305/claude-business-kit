"""Kit integrity tests. Standard library only: python3 -m unittest discover tests"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGIN = ROOT / "plugins" / "business-kit"
SKILLS = sorted(p for p in (PLUGIN / "skills").iterdir() if p.is_dir())
EXPECTED = {"onboarding", "design-interview", "website-builder", "app-builder", "publish-site", "content-creator", "personal-brand", "video-editor"}
ALLOWED_KEYS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
TEMPLATE = PLUGIN / "skills" / "website-builder" / "assets" / "site-template"
CHECKER = PLUGIN / "skills" / "website-builder" / "scripts" / "check_site.py"


def frontmatter(path: Path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n", text, flags=re.S)
    if not m:
        raise AssertionError(f"{path}: no frontmatter")
    out = {}
    for line in m.group(1).splitlines():
        key, _, value = line.partition(":")
        out[key.strip()] = value.strip()
    return out


class TestStructure(unittest.TestCase):
    def test_all_skills_present(self):
        self.assertEqual({s.name for s in SKILLS}, EXPECTED)

    def test_frontmatter(self):
        for s in SKILLS:
            fm = frontmatter(s / "SKILL.md")
            self.assertEqual(fm.get("name"), s.name, s)
            self.assertTrue(set(fm) <= ALLOWED_KEYS, f"{s.name}: keys {set(fm) - ALLOWED_KEYS} rejected by claude.ai")
            desc = fm.get("description", "")
            self.assertTrue(50 < len(desc) <= 1024, f"{s.name}: description length {len(desc)}")
            self.assertNotIn("<", desc)
            self.assertNotIn(">", desc)

    def test_links_resolve(self):
        for s in SKILLS:
            for md in s.rglob("*.md"):
                for target in re.findall(r"\]\(([^)#]+)\)", md.read_text(encoding="utf-8")):
                    if target.startswith("http"):
                        continue
                    self.assertTrue((md.parent / target).exists(), f"{md.relative_to(ROOT)} -> {target}")

    def test_shared_copies_in_sync(self):
        shared = {p.name: p.read_bytes() for p in (ROOT / "shared").glob("*.md")}
        for s in SKILLS:
            copies = {p.name: p.read_bytes() for p in (s / "references" / "_shared").glob("*.md")}
            self.assertEqual(copies, shared, f"{s.name}: run scripts/sync_shared.sh")

    def test_manifests(self):
        market = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text())
        self.assertIn("owner", market)
        for p in market["plugins"]:
            self.assertTrue((ROOT / p["source"]).is_dir(), p["source"])
            plugin = json.loads((ROOT / p["source"] / ".claude-plugin" / "plugin.json").read_text())
            self.assertEqual(plugin["name"], p["name"])


class TestTemplate(unittest.TestCase):
    def test_template_passes_structural_gate(self):
        r = subprocess.run([sys.executable, str(CHECKER), str(TEMPLATE), "--template"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_unfilled_template_fails_full_gate(self):
        r = subprocess.run([sys.executable, str(CHECKER), str(TEMPLATE)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)
        self.assertIn("unfilled placeholder", r.stdout)

    def test_vercel_json_valid(self):
        json.loads((TEMPLATE / "vercel.json").read_text())


VIDEO_SCRIPTS = PLUGIN / "skills" / "video-editor" / "scripts"
sys.path.insert(0, str(VIDEO_SCRIPTS))


class TestVideoScripts(unittest.TestCase):
    WORDS = {"segments": [{"words": [
        {"word": " הסדנה", "start": 0.0, "end": 0.4}, {"word": " ב", "start": 0.45, "end": 0.5},
        {"word": "-8", "start": 0.5, "end": 0.9}, {"word": " בינואר,", "start": 0.95, "end": 1.5},
        {"word": " ב", "start": 1.6, "end": 1.65}, {"word": "-10", "start": 1.65, "end": 2.0},
        {"word": " בבוקר", "start": 2.05, "end": 2.6}]}]}

    def _write(self, data):
        import tempfile
        f = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8")
        json.dump(data, f, ensure_ascii=False)
        f.close()
        return f.name

    def test_split_tokens_are_glued(self):
        import words_to_srt
        words = [w["word"] for w in words_to_srt.load_words(self._write(self.WORDS))]
        self.assertEqual(words, ["הסדנה", "ב-8", "בינואר,", "ב-10", "בבוקר"])

    def test_cues_are_short_and_frame_aligned(self):
        import words_to_srt
        cues = words_to_srt.fix_timing(words_to_srt.group(words_to_srt.load_words(self._write(self.WORDS))))
        for c in cues:
            self.assertLessEqual(len(c["text"]), 18)
            self.assertAlmostEqual(c["start"] * 30, round(c["start"] * 30), places=6)
        for a, b in zip(cues, cues[1:]):
            self.assertLessEqual(a["end"], b["start"])

    def test_remap_after_cut_keeps_glue_and_shifts_time(self):
        import cut_video
        out = cut_video.remap_words(self._write(self.WORDS), [(0.0, 0.42), (0.44, 2.7)])
        self.assertEqual([w["word"] for w in out], [" הסדנה", " ב-8", " בינואר,", " ב-10", " בבוקר"])
        self.assertAlmostEqual(out[1]["start"], 0.42 + 0.01, places=3)

    def test_hebrew_visual_order(self):
        try:
            import burn_captions
        except ImportError:
            self.skipTest("Pillow not installed")
        if burn_captions.features.check("raqm"):
            self.skipTest("Pillow shapes RTL itself")
        v = burn_captions.visual_order
        self.assertEqual(v("ב-10 בבוקר"), "רקובב 10-ב")
        self.assertEqual(v("10% הנחה"), "החנה 10%")
        self.assertEqual(v("(בערך) 3.5 שעות"), "תועש 3.5 (ךרעב)")

    def test_end_to_end_with_ffmpeg(self):
        import shutil
        import tempfile
        if not shutil.which("ffmpeg"):
            self.skipTest("ffmpeg not installed")
        try:
            import PIL  # noqa: F401
        except ImportError:
            self.skipTest("Pillow not installed")
        d = Path(tempfile.mkdtemp())
        src = d / "src.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=c=gray:s=540x960:r=30:d=3",
                        "-f", "lavfi", "-i", "sine=f=300:d=3", "-shortest", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", str(src)], check=True)
        (d / "keep.json").write_text("[[0.0, 1.0], [1.5, 3.0]]")
        words = self._write(self.WORDS)
        run = lambda *a: subprocess.run([sys.executable, *map(str, a)], check=True, capture_output=True)
        run(VIDEO_SCRIPTS / "cut_video.py", src, d / "keep.json", d / "cut.mp4", "--words", words)
        run(VIDEO_SCRIPTS / "words_to_srt.py", d / "cut.words.json", d / "c.srt")
        run(VIDEO_SCRIPTS / "burn_captions.py", d / "cut.mp4", d / "c.srt", d / "cap.mp4")
        run(VIDEO_SCRIPTS / "loudnorm.py", d / "cap.mp4", d / "final.mp4")
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                    str(d / "final.mp4")], capture_output=True, text=True).stdout)
        self.assertAlmostEqual(dur, 2.5, delta=0.1)


if __name__ == "__main__":
    unittest.main()
