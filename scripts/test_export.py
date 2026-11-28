"""Tests for scripts/export.py. Run: python3 -m unittest discover -s scripts -p 'test_*.py'"""

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import export  # noqa: E402

REPO = Path(__file__).resolve().parents[1]


class ExportTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        for name in ("knowledge", "research", "schemas", "manifest.json", "README.md"):
            src = REPO / name
            if src.is_dir():
                shutil.copytree(src, self.tmp / name, ignore=shutil.ignore_patterns("private"))
            else:
                shutil.copy(src, self.tmp / name)
        (self.tmp / "research/private").mkdir()
        (self.tmp / "research/private/denylist.txt").write_text("# test\nacme-internal\n")

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp)

    def errors(self) -> list[str]:
        return export.build(self.tmp)[1].errors

    def append(self, rel: str, text: str) -> None:
        with open(self.tmp / rel, "a", encoding="utf-8") as f:
            f.write(text)

    def assertError(self, fragment: str) -> None:
        errs = self.errors()
        self.assertTrue(any(fragment in e for e in errs), f"no error containing {fragment!r}: {errs}")

    def test_repository_is_valid(self) -> None:
        self.assertEqual(self.errors(), [])

    def test_denylisted_term(self) -> None:
        self.append("knowledge/references/go/REFERENCE.md", "\nSeen in acme-internal.\n")
        self.assertError("denylisted term")

    def test_denylist_also_covers_research(self) -> None:
        self.append("research/calibration.md", "\nACME-INTERNAL\n")
        self.assertError("research/calibration.md: contains a denylisted term")

    def test_private_dir_is_not_scanned(self) -> None:
        (self.tmp / "research/private/notes.md").write_text("acme-internal password: hunter2hunter2\n")
        self.assertEqual(self.errors(), [])

    def test_secret_patterns(self) -> None:
        for line in ("password: s3cr3tvalue", "AKIAABCDEFGHIJKLMNOP", "owner@example.com",
                     "module git.example.org/team/app"):
            with self.subTest(line=line):
                self.tearDown()
                self.setUp()
                self.append("knowledge/ENGINEERING.md", f"\n{line}\n")
                self.assertTrue(any("pattern" in e for e in self.errors()), line)

    def test_placeholder_is_not_a_secret(self) -> None:
        self.append("knowledge/ENGINEERING.md", "\npassword: ${DB_PASSWORD}\n")
        self.assertEqual(self.errors(), [])

    def test_unbalanced_fence(self) -> None:
        self.append("knowledge/standards/go/STANDARD.md", "\n```go\nx := 1\n``\n")
        self.assertError("code fence")

    def test_duplicate_rule(self) -> None:
        self.append("knowledge/standards/go/STANDARD.md", "\n- GO-01 MUST repeat. [L1]\n")
        self.assertError("duplicate rule GO-01")

    def test_wrong_prefix(self) -> None:
        self.append("knowledge/standards/go/STANDARD.md", "\n- DB-99 MUST be elsewhere. [L1]\n")
        self.assertError("does not use prefix GO")

    def test_unregistered_source(self) -> None:
        self.append("knowledge/standards/go/STANDARD.md", "\n- GO-99 SHOULD cite. [Z9]\n")
        self.assertError("unregistered source Z9")

    def test_missing_citation(self) -> None:
        self.append("knowledge/standards/go/STANDARD.md", "\n- GO-98 SHOULD cite something.\n")
        self.assertError("no citation")

    def test_undefined_rule_reference(self) -> None:
        self.append("knowledge/roles/developer/ROLE.md", "\nSee GO-77.\n")
        self.assertError("undefined rule GO-77")

    def test_undefined_decision_reference(self) -> None:
        self.append("knowledge/roles/developer/ROLE.md", "\nSee D-99.\n")
        self.assertError("undefined decision D-99")

    def test_orphan_markdown(self) -> None:
        (self.tmp / "knowledge/standards/extra.md").write_text("# Orphan\n")
        self.assertError("not listed in manifest.json")

    def test_bootstrap_budget(self) -> None:
        self.append("knowledge/ENGINEERING.md", "\n" + "x" * export.BOOTSTRAP_BUDGET_BYTES + "\n")
        self.assertError("bootstrap entries total")

    def test_schema_rejects_unknown_load(self) -> None:
        manifest = (self.tmp / "manifest.json").read_text().replace('"on-demand"', '"lazy"', 1)
        (self.tmp / "manifest.json").write_text(manifest)
        self.assertError("unknown load")

    def edit_manifest(self, path: str, **fields) -> None:
        manifest = json.loads((self.tmp / "manifest.json").read_text())
        for entry in manifest["entries"]:
            if entry["path"] == path:
                entry.update(fields)
                for key, value in fields.items():
                    if value is None:
                        del entry[key]
        (self.tmp / "manifest.json").write_text(json.dumps(manifest))

    def test_unknown_role(self) -> None:
        self.edit_manifest("knowledge/standards/go/STANDARD.md", roles=["tester"])
        self.assertError("unknown role 'tester'")

    def test_unknown_language(self) -> None:
        self.edit_manifest("knowledge/standards/go/STANDARD.md", languages=["cobol"])
        self.assertError("unknown language 'cobol'")

    def test_missing_status(self) -> None:
        self.edit_manifest("knowledge/standards/go/STANDARD.md", status=None)
        self.assertError("status must be one of")

    def test_role_definition_applies_to_its_role(self) -> None:
        self.edit_manifest("knowledge/roles/lead/ROLE.md", roles=["developer"])
        self.assertError("a role definition must declare roles ['lead']")

    def test_budget_is_per_role(self) -> None:
        # Text added to a standard that only reviewers bootstrap must count for reviewers only.
        self.append("knowledge/standards/code-review/STANDARD.md", "\n" + "x" * 2_000 + "\n")
        entries = [e for e in export.build(self.tmp)[0]["entries"] if "content" in e]
        self.assertGreater(export.bootstrap_bytes(entries, "reviewer", {"go"}),
                           export.bootstrap_bytes(entries, "developer", {"go"}))
        self.assertLess(export.bootstrap_bytes(entries, "lead", {"go"}), 12_000)

    def test_language_scoped_entry_skipped_for_other_languages(self) -> None:
        entries = [e for e in export.build(self.tmp)[0]["entries"] if "content" in e]
        go_only = export.bootstrap_bytes(entries, "developer", {"go"})
        both = export.bootstrap_bytes(entries, "developer", {"go", "typescript"})
        self.assertLess(go_only, both)

    def test_guide_chapter_size_limit(self) -> None:
        self.append("knowledge/guides/go-service/02-entrypoints-config.md", "\n" + "x" * export.GUIDE_MAX_BYTES + "\n")
        self.assertError("split guide chapters above")

    def test_decision_citation_must_exist(self) -> None:
        self.append("knowledge/standards/go/STANDARD.md", "\n- GO-97 SHOULD cite a decision. [Local approved policy D-29, D-98]\n")
        self.assertError("undefined decision D-98")

    def test_profile_kind_is_accepted(self) -> None:
        manifest = json.loads((self.tmp / "manifest.json").read_text())
        self.assertIn("profiles", {e["kind"] for e in manifest["entries"]})
        self.assertEqual(self.errors(), [])

    def test_committed_pack_is_current(self) -> None:
        pack, report = export.build(REPO)
        self.assertEqual(report.errors, [])
        self.assertEqual((REPO / "dist/knowledge-pack.json").read_text(encoding="utf-8"), export.render(pack))


if __name__ == "__main__":
    unittest.main()
