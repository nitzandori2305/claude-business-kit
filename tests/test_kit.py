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
EXPECTED = {"onboarding", "design-interview", "website-builder", "app-builder", "publish-site", "content-creator", "personal-brand"}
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


if __name__ == "__main__":
    unittest.main()
