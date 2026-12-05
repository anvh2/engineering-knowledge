"""Human documentation must remain outside agent knowledge distribution."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class HandbookTests(unittest.TestCase):
    def test_distribution_isolation(self):
        for name in ("manifest.json", "dist/knowledge-pack.json"):
            data = json.loads((ROOT / name).read_text(encoding="utf-8"))
            for entry in data["entries"]:
                path = (ROOT / entry["path"]).resolve()
                self.assertTrue(path.is_relative_to(ROOT / "knowledge"), entry["path"])

    def test_translation_pairs_and_links(self):
        pages = [ROOT / "README.md", ROOT / "README.vi.md"]
        pages += sorted((ROOT / "handbook").rglob("*.md"))
        self.assertGreater(len(pages), 2)
        for page in pages:
            peer = page.with_name(page.name.replace(".vi.md", ".md") if
                                  page.name.endswith(".vi.md") else page.stem + ".vi.md")
            self.assertTrue(peer.is_file(), str(peer))
            content = page.read_text(encoding="utf-8")
            self.assertIn("(" + peer.name + ")", content.splitlines()[0])
            # Check relative Markdown links in the handbook and translated landing page.
            if page == ROOT / "README.md":
                continue
            for target in re.findall(r"\]\(([^)]+)\)", content):
                if "://" in target or target.startswith("#"):
                    continue
                self.assertTrue((page.parent / target.split("#")[0]).exists(),
                                f"{page}: {target}")
