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
        review = next(e for e in entries if e["id"] == "standards.code-review.STANDARD.md")
        self.assertTrue(export.applies(review, "reviewer", {"go"}))
        self.assertFalse(export.applies(review, "developer", {"go"}))
        self.assertLess(export.bootstrap_bytes(entries, "lead", {"go"}), 12_000)

    def test_core_standards_are_bootstrap_for_their_roles(self) -> None:
        entries = [e for e in export.build(self.tmp)[0]["entries"] if "content" in e]

        def core(role: str, languages: set[str]) -> set[str]:
            names = {f"standards.{n}.STANDARD.md" for n in ("go", "testing", "code-review")}
            return {e["id"].split(".")[1] for e in entries
                    if e["id"] in names and export.applies(e, role, languages)}

        self.assertEqual(core("lead", {"go"}), set())
        self.assertEqual(core("architect", {"go"}), {"go"})
        self.assertEqual(core("developer", {"go"}), {"go", "testing"})
        self.assertEqual(core("developer", {"typescript"}), {"testing"})
        self.assertEqual(core("reviewer", {"go"}), {"go", "testing", "code-review"})

    def test_language_scoped_entry_skipped_for_other_languages(self) -> None:
        entries = [e for e in export.build(self.tmp)[0]["entries"] if "content" in e]
        go_only = export.bootstrap_bytes(entries, "developer", {"go"})
        both = export.bootstrap_bytes(entries, "developer", {"go", "typescript"})
        self.assertLessEqual(go_only, both)
        self.assertTrue(any(e["languages"] == ["go"] and e["load"] == "on-demand"
                            for e in entries if e.get("languages") == ["go"]))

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

    def test_generated_artifacts_use_identical_top_level_order(self) -> None:
        pack, report = export.build(self.tmp)
        self.assertEqual(report.errors, [])
        metadata = export.manifest_from_pack(pack)
        self.assertEqual(list(pack.keys()), list(metadata.keys()))
        self.assertEqual(list(pack.keys())[-1], "entries")

    def test_group_coverage(self) -> None:
        pack, report = export.build(self.tmp)
        self.assertEqual(report.errors, [])
        group_ids = {group["id"] for group in pack["groups"]}
        for entry in pack["entries"]:
            self.assertIn(entry["group"], group_ids)
            self.assertTrue(entry["capabilities"])

    def test_unknown_group_in_frontmatter(self) -> None:
        self.replace(self.GO_STANDARD, "group: development", "group: unknown-group")
        self.assertError("unknown knowledge group")

    def test_group_metadata_from_markdown(self) -> None:
        self.replace(self.GO_STANDARD, "group: development", "group: quality")
        pack, report = export.build(self.tmp)
        self.assertEqual(report.errors, [])
        go = next(e for e in pack["entries"] if e["path"] == self.GO_STANDARD)
        self.assertEqual(go["group"], "quality")
        self.assertIn("manifest.json", export.stale_outputs(self.tmp, pack))

    def test_group_is_required(self) -> None:
        self.replace(self.GO_STANDARD, "group: development\n", "")
        self.assertError("frontmatter group is required")

    def test_duplicate_capabilities(self) -> None:
        self.replace(self.GO_STANDARD, "capabilities: backend",
                     "capabilities: backend, backend")
        self.assertError("invalid or duplicate capabilities")

    # Document metadata (YAML frontmatter)

    GO_STANDARD = "knowledge/standards/go/STANDARD.md"

    def replace(self, rel: str, old: str, new: str) -> None:
        path = self.tmp / rel
        text = path.read_text()
        self.assertIn(old, text)
        path.write_text(text.replace(old, new, 1))

    def test_metadata_flows_into_manifest_and_pack(self) -> None:
        pack, report = export.build(self.tmp)
        self.assertEqual(report.errors, [])
        go = next(e for e in pack["entries"] if e["path"] == self.GO_STANDARD)
        self.assertEqual(go["title"], "Go engineering standard")
        self.assertTrue(go["description"])
        listed = export.manifest_from_pack(pack)["entries"]
        self.assertTrue(all(e["title"] and e["description"] for e in listed))
        self.assertFalse(any("content" in e or "sha256" in e for e in listed))

    def test_content_keeps_the_whole_file(self) -> None:
        pack = export.build(self.tmp)[0]
        go = next(e for e in pack["entries"] if e["path"] == self.GO_STANDARD)
        self.assertEqual(go["content"], (self.tmp / self.GO_STANDARD).read_text())

    def test_markdown_is_the_source_of_metadata(self) -> None:
        self.edit_manifest(self.GO_STANDARD, title="Edited in the manifest")
        go = next(e for e in export.build(self.tmp)[0]["entries"] if e["path"] == self.GO_STANDARD)
        self.assertEqual(go["title"], "Go engineering standard")

    def test_stale_manifest_is_detected(self) -> None:
        self.replace(self.GO_STANDARD, "title: Go engineering standard", "title: Go standard")
        pack, report = export.build(self.tmp)
        self.assertEqual(report.errors, [])
        self.assertIn("manifest.json", export.stale_outputs(self.tmp, pack))

    def test_missing_frontmatter(self) -> None:
        path = self.tmp / self.GO_STANDARD
        path.write_text(export.split_frontmatter(path.read_text())[1])
        self.assertError("missing YAML frontmatter")

    def test_missing_description(self) -> None:
        text = (self.tmp / self.GO_STANDARD).read_text()
        line = next(l for l in text.splitlines() if l.startswith("description:"))
        self.replace(self.GO_STANDARD, line + "\n", "")
        self.assertError("frontmatter description is required")

    def test_unknown_frontmatter_key(self) -> None:
        self.replace(self.GO_STANDARD, "title: Go engineering standard", "title: Go engineering standard\nowner: someone")
        self.assertError("unknown frontmatter key 'owner'")

    def test_title_limits(self) -> None:
        self.replace(self.GO_STANDARD, "title: Go engineering standard", "title: " + "x" * (export.TITLE_MAX + 1))
        self.assertError("title must be at most")

    def test_description_limits(self) -> None:
        text = (self.tmp / self.GO_STANDARD).read_text()
        line = next(l for l in text.splitlines() if l.startswith("description:"))
        self.replace(self.GO_STANDARD, line, "description: Too short")
        self.assertError("description must be")

    def test_duplicate_title(self) -> None:
        self.replace("knowledge/standards/general/STANDARD.md", "title: General engineering standard",
                     "title: Go engineering standard")
        self.assertError("is already used by")

    def test_unsafe_plain_value_is_rejected(self) -> None:
        for title in ("Go: engineering standard", "Go engineering standard:", "- Go standard", "Go #standard"):
            with self.subTest(title=title):
                self.tearDown()
                self.setUp()
                self.replace(self.GO_STANDARD, "title: Go engineering standard", f"title: {title}")
                self.assertError("double-quote it")

    def test_quoted_title_is_accepted(self) -> None:
        self.replace(self.GO_STANDARD, "title: Go engineering standard", 'title: "Go: engineering standard"')
        go = next(e for e in export.build(self.tmp)[0]["entries"] if e["path"] == self.GO_STANDARD)
        self.assertEqual(go["title"], "Go: engineering standard")
        self.assertEqual(self.errors(), [])

    def test_old_pack_without_metadata_is_valid(self) -> None:
        pack = export.build(self.tmp)[0]
        for e in pack["entries"]:
            e.pop("title")
            e.pop("description")
        report = export.Report()
        export.validate_schema(self.tmp, pack, report)
        self.assertEqual(report.errors, [])

    def test_committed_manifest_is_current(self) -> None:
        pack, report = export.build(REPO)
        self.assertEqual(report.errors, [])
        self.assertNotIn("manifest.json", export.stale_outputs(REPO, pack))

    def test_committed_pack_is_current(self) -> None:
        pack, report = export.build(REPO)
        self.assertEqual(report.errors, [])
        self.assertEqual((REPO / "dist/knowledge-pack.json").read_text(encoding="utf-8"), export.render(pack))


if __name__ == "__main__":
    unittest.main()
