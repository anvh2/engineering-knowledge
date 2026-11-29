import tempfile
import unittest
from pathlib import Path

from audit import audit
from export import Report


class AuditTest(unittest.TestCase):
    def check(self, content):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "research").mkdir()
            (root / "research/decisions.md").write_text(
                "## Approved by the owner\n| D-01 | yes |\n## Open for owner review\n| D-02 | no |\n"
            )
            report = Report()
            audit(root, {"entries": [{"path": "knowledge/example.md", "content": content}]}, report)
            return report

    def test_unapproved_decision(self):
        self.assertTrue(self.check("- GO-01 MUST format. [Local approved policy D-02]").errors)

    def test_approved_decision(self):
        self.assertFalse(self.check("- GO-01 MUST format. [Local approved policy D-01]").errors)

    def test_broken_link(self):
        self.assertTrue(self.check("[missing](missing.md)").errors)

    def test_duplicate_wording(self):
        self.assertTrue(self.check("- GO-01 MUST format. [Local proposed policy]\n- GO-02 MUST format. [Local proposed policy]").warnings)

    def test_fenced_example(self):
        self.assertFalse(self.check("```md\n[missing](missing.md)\n```").errors)
