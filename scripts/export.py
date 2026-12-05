"""Validate the knowledge sources and regenerate dist/knowledge-pack.json.

Usage:
    python3 scripts/export.py          # validate, then write the pack
    python3 scripts/export.py --check  # validate and fail if the committed pack is stale

Standard library only. Exit status 1 on any validation error.
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KINDS = {"engineering", "lesson", "roles", "skills", "standards", "references", "guides", "profiles"}
LOADS = {"bootstrap", "on-demand"}
STATUSES = {"draft", "approved"}
ROLES = {"architect", "developer", "lead", "reviewer"}
LANGUAGES = {"go", "typescript"}
BOOTSTRAP_BUDGET_BYTES = 24_000  # per role, for the entries that role loads at agent start
ENTRY_WARN_BYTES = 3_500  # bootstrap entries above this deserve a split
GUIDE_WARN_BYTES = 6_500  # guide chapters should stay around 6 KB
GUIDE_MAX_BYTES = 7_500  # split a guide chapter before it grows past this

# Document metadata contract: YAML frontmatter at the top of every knowledge document.
META_KEYS = {"title", "description", "name", "group", "capabilities"}  # `name` is kept for skills that harnesses load
META_REQUIRED = ("title", "description", "group", "capabilities")
META_LINE = re.compile(r"^([a-z][a-z_]*):[ \t]*(.*)$")
UNSAFE_PLAIN = re.compile(r": | #|:$|^[-?:,\[\]{}#&*!|>'%@`]")
TITLE_MAX = 80
DESCRIPTION_MIN, DESCRIPTION_MAX = 20, 200
# Key order of a manifest entry; metadata keys are generated from frontmatter by this script.
ENTRY_KEYS = ("id", "title", "description", "path", "kind", "load", "status", "roles", "languages", "group", "capabilities")

# Rule prefix expected in each standard directory.
PREFIX = {
    "architecture": "ARC", "autonomy": "AUT", "code-review": "REV", "database": "DB",
    "delivery": "DEL", "general": "GEN", "go": "GO", "messaging": "MSG", "observability": "OBS",
    "security": "SEC", "testing": "TST",
}
RULE_LINE = re.compile(r"^- ([A-Z]{2,4})-(\d{2}) (MUST|SHOULD|MAY)\b(.*)$")
RULE_REF = re.compile(r"\b(" + "|".join(sorted(set(PREFIX.values()))) + r")-\d{2}\b")
DECISION_REF = re.compile(r"\bD-\d{2}\b")
SOURCE_DEF = re.compile(r"^- ([A-Z]\d) https?://", re.M)
CITATION = re.compile(r"\[([^\]]+)\]")

# Generic confidentiality patterns, applied to everything that is committed or exported.
SECRET_PATTERNS = [
    ("private key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("AWS access key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("email address", re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")),
    ("credential assignment", re.compile(
        r"(?i)\b(password|passwd|secret|api[_-]?key|token)\b\s*[:=]\s*['\"]?[^\s'\"<>$]{8,}")),
    ("private git host", re.compile(r"(?i)\bgit\.(?!hub\b)[a-z0-9-]+\.(org|com|net|io|vn)\b")),
]
SCAN_ROOTS = ["knowledge", "research", "dist", "schemas", "scripts", "README.md", "AGENTS.md",
              "CLAUDE.md", "manifest.json", "handbook", "README.vi.md"]
SCAN_SKIP = {"research/private"}


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def error(self, msg: str) -> None:
        self.errors.append(msg)

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)


def load_denylist(root: Path) -> list[str]:
    path = root / "research/private/denylist.txt"
    if not path.exists():
        return []
    terms = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            terms.append(line.lower())
    return terms


def scan_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for name in SCAN_ROOTS:
        p = root / name
        if p.is_file():
            files.append(p)
        elif p.is_dir():
            for f in sorted(p.rglob("*")):
                rel = f.relative_to(root).as_posix()
                if f.is_file() and not any(rel.startswith(s) for s in SCAN_SKIP) \
                        and "__pycache__" not in rel:
                    files.append(f)
    return files


def check_confidentiality(root: Path, report: Report) -> None:
    deny = load_denylist(root)
    if not deny:
        report.warn("research/private/denylist.txt not found: only generic secret patterns checked")
    for f in scan_files(root):
        rel = f.relative_to(root).as_posix()
        if rel == "scripts/export.py" or rel.startswith("scripts/test_"):
            continue  # the checker and its tests contain the patterns themselves
        try:
            text = f.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        low = text.lower()
        for term in deny:
            if term in low:
                report.error(f"{rel}: contains a denylisted term (see research/private/denylist.txt)")
                break
        for label, pattern in SECRET_PATTERNS:
            if pattern.search(text):
                report.error(f"{rel}: matches {label} pattern")


def check_markdown(rel: str, text: str, report: Report) -> None:
    fences = [l for l in text.splitlines() if l.lstrip().startswith("``")]
    for l in fences:
        if not l.lstrip().startswith("```"):
            report.error(f"{rel}: malformed code fence {l.strip()!r}")
    if len(fences) % 2:
        report.error(f"{rel}: unbalanced code fences")


def check_rules(rel: str, text: str, sources: set[str], seen: dict[str, str], report: Report) -> None:
    parts = rel.split("/")
    expected = PREFIX.get(parts[2]) if len(parts) > 3 and parts[1] == "standards" else None
    for n, line in enumerate(text.splitlines(), 1):
        m = RULE_LINE.match(line)
        if not m:
            if re.match(r"^- [A-Z]{2,4}-\d{2} ", line):
                report.error(f"{rel}:{n}: rule lacks MUST/SHOULD/MAY keyword")
            continue
        rule_id = f"{m.group(1)}-{m.group(2)}"
        if expected and m.group(1) != expected:
            report.error(f"{rel}:{n}: {rule_id} does not use prefix {expected}")
        if rule_id in seen:
            report.error(f"{rel}:{n}: duplicate rule {rule_id} (first in {seen[rule_id]})")
        seen[rule_id] = rel
        cites = CITATION.findall(m.group(4))
        if not cites:
            report.error(f"{rel}:{n}: {rule_id} has no citation or policy tag")
        for cite in cites:
            for token in (t.strip() for t in re.split(r"[,;]", cite)):
                if re.fullmatch(r"[A-Z]\d", token):
                    if token not in sources:
                        report.error(f"{rel}:{n}: {rule_id} cites unregistered source {token}")
                elif DECISION_REF.fullmatch(token):
                    continue  # decision IDs are checked against research/decisions.md in build()
                elif not token.startswith("Local"):
                    report.error(f"{rel}:{n}: {rule_id} has unknown citation {token!r}")


def check_applicability(rel: str, entry: dict, report: Report) -> None:
    """Validate status, roles and languages. Absent roles means every role; absent languages means
    language-neutral. A role definition applies only to its own role."""
    if entry.get("status") not in STATUSES:
        report.error(f"{rel}: status must be one of {sorted(STATUSES)}")
    for key, allowed in (("roles", ROLES), ("languages", LANGUAGES)):
        if key not in entry:
            continue
        values = entry[key]
        if not isinstance(values, list) or not values:
            report.error(f"{rel}: {key} must be a non-empty list when present")
            continue
        for v in values:
            if v not in allowed:
                report.error(f"{rel}: unknown {key[:-1]} {v!r}")
    parts = rel.split("/")
    if len(parts) == 4 and parts[1] == "roles" and entry.get("roles") != [parts[2]]:
        report.error(f"{rel}: a role definition must declare roles [{parts[2]!r}]")


def applies(entry: dict, role: str, languages: set[str]) -> bool:
    if entry.get("load") != "bootstrap":
        return False
    if "roles" in entry and role not in entry["roles"]:
        return False
    return "languages" not in entry or bool(set(entry["languages"]) & languages)


def bootstrap_bytes(entries: list[dict], role: str, languages: set[str]) -> int:
    """Body bytes (frontmatter excluded) of the bootstrap entries a role loads."""
    return sum(len(split_frontmatter(e["content"])[1].encode("utf-8"))
               for e in entries if applies(e, role, languages))


def split_frontmatter(text: str) -> tuple[list[str] | None, str]:
    """Return (frontmatter lines, body). Frontmatter is a leading block between two '---' lines."""
    if not text.startswith("---\n"):
        return None, text
    end = text.find("\n---\n", 3)
    if end == -1:
        return None, text
    return text[4:end].split("\n"), text[end + 5:]


def parse_metadata(rel: str, text: str, report: Report) -> dict[str, str]:
    """Parse and validate the YAML frontmatter subset used by knowledge documents:
    one `key: value` per line, plain or double-quoted scalars, keys from META_KEYS."""
    lines, _ = split_frontmatter(text)
    if lines is None:
        report.error(f"{rel}: missing YAML frontmatter (--- title/description ---) at the top")
        return {}
    meta: dict[str, str] = {}
    for n, line in enumerate(lines, 2):
        m = META_LINE.match(line)
        if not m:
            report.error(f"{rel}:{n}: frontmatter lines must be `key: value`")
            continue
        key, value = m.group(1), m.group(2).strip()
        if key not in META_KEYS:
            report.error(f"{rel}:{n}: unknown frontmatter key {key!r}; allowed: {', '.join(sorted(META_KEYS))}")
            continue
        if key in meta:
            report.error(f"{rel}:{n}: duplicate frontmatter key {key!r}")
            continue
        if value.startswith('"'):
            if len(value) < 2 or not value.endswith('"') or '"' in value[1:-1] or "\\" in value:
                report.error(f"{rel}:{n}: {key} must be one double-quoted string without inner quotes")
                continue
            value = value[1:-1]
        elif UNSAFE_PLAIN.search(value):
            report.error(f"{rel}:{n}: {key} contains ': ', ' #' or a leading YAML indicator; double-quote it")
            continue
        meta[key] = value
    for key in META_REQUIRED:
        if not meta.get(key):
            report.error(f"{rel}: frontmatter {key} is required")
    title, description = meta.get("title", ""), meta.get("description", "")
    if title and (len(title) > TITLE_MAX or title.endswith(".") or title != title.strip()):
        report.error(f"{rel}: title must be at most {TITLE_MAX} characters, trimmed, without a final period")
    if description and not DESCRIPTION_MIN <= len(description) <= DESCRIPTION_MAX:
        report.error(f"{rel}: description must be {DESCRIPTION_MIN} to {DESCRIPTION_MAX} characters")
    if title and description and title.lower() == description.lower():
        report.error(f"{rel}: description must add information beyond the title")
    return meta


def manifest_from_pack(pack: dict) -> dict:
    """The manifest as stored in manifest.json: pack entries without generated content."""
    manifest = {k: v for k, v in pack.items() if k != "entries"}
    manifest["entries"] = [{k: e[k] for k in ENTRY_KEYS if k in e} for e in pack.get("entries", [])]
    return manifest


def build(root: Path = ROOT) -> tuple[dict, Report]:
    report = Report()
    manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    # Canonicalize top-level ordering before generating either artifact.
    # Otherwise an added top-level field can cause an endless stale-output diff.
    if "entries" in manifest:
        entries = manifest.pop("entries")
        manifest["entries"] = entries
    sources = set(SOURCE_DEF.findall((root / "research/sources.md").read_text(encoding="utf-8")))
    decisions_path = root / "research/decisions.md"
    decisions = set(DECISION_REF.findall(decisions_path.read_text(encoding="utf-8"))) \
        if decisions_path.exists() else set()

    for key in ("schemaVersion", "id", "version", "status", "language", "entries"):
        if key not in manifest:
            report.error(f"manifest.json: missing {key}")
    if manifest.get("status") not in {"draft", "approved"}:
        report.error("manifest.json: status must be draft or approved")

    groups = manifest.get("groups", [])
    group_ids = [g.get("id") for g in groups]
    if not groups or len(set(group_ids)) != len(group_ids) or any(not g for g in group_ids):
        report.error("manifest.json: invalid or duplicate group IDs")
    if any(not g.get("title") for g in groups):
        report.error("manifest.json: missing group title")

    knowledge = (root / "knowledge").resolve()
    ids: set[str] = set()
    paths: set[str] = set()
    rules: dict[str, str] = {}
    texts: dict[str, str] = {}
    titles: dict[str, str] = {}
    for entry in manifest.get("entries", []):
        for key in ("id", "path", "kind", "load"):
            if key not in entry:
                report.error(f"manifest entry {entry}: missing {key}")
        rel = entry.get("path", "")
        path = (root / rel).resolve()
        if not path.is_relative_to(knowledge) or path.suffix != ".md":
            report.error(f"{rel}: entries must be .md files under knowledge/")
            continue
        if entry.get("id") in ids or rel in paths:
            report.error(f"{rel}: duplicate entry id or path")
        ids.add(entry.get("id"))
        paths.add(rel)
        if entry.get("kind") not in KINDS:
            report.error(f"{rel}: unknown kind {entry.get('kind')!r}")
        if entry.get("load") not in LOADS:
            report.error(f"{rel}: unknown load {entry.get('load')!r}")
        check_applicability(rel, entry, report)
        if not path.exists():
            report.error(f"{rel}: file missing")
            continue
        text = path.read_text(encoding="utf-8")
        texts[rel] = text
        meta = parse_metadata(rel, text, report)
        for key in ("title", "description"):
            entry.pop(key, None)  # always regenerated from Markdown
            if meta.get(key):
                entry[key] = meta[key]
        entry.pop("group", None)
        entry.pop("capabilities", None)
        group = meta.get("group")
        if group:
            entry["group"] = group
            if group not in group_ids:
                report.error(f"{rel}: unknown knowledge group {group!r}")
        raw_capabilities = meta.get("capabilities")
        if raw_capabilities:
            tags = [tag.strip() for tag in raw_capabilities.split(",")]
            if any(not tag for tag in tags) or len(tags) != len(set(tags)):
                report.error(f"{rel}: invalid or duplicate capabilities")
            else:
                entry["capabilities"] = tags
        title = meta.get("title", "").lower()
        if title and title in titles:
            report.error(f"{rel}: title {meta['title']!r} is already used by {titles[title]}")
        titles.setdefault(title, rel)
        entry["content"] = text  # the whole file, unchanged, as in earlier packs
        entry["sha256"] = hashlib.sha256(text.encode("utf-8")).hexdigest()
        body = split_frontmatter(text)[1]
        check_markdown(rel, body, report)
        check_rules(rel, body, sources, rules, report)

    for f in sorted(knowledge.rglob("*.md")):
        rel = f.relative_to(root.resolve()).as_posix()
        if rel not in paths:
            report.error(f"{rel}: not listed in manifest.json")

    for rel, text in texts.items():
        for ref in sorted({m.group(0) for m in RULE_REF.finditer(text)}):
            if ref not in rules:
                report.error(f"{rel}: references undefined rule {ref}")
        for ref in sorted(set(DECISION_REF.findall(text))):
            if ref not in decisions:
                report.error(f"{rel}: references undefined decision {ref}")

    entries = [e for e in manifest.get("entries", []) if "content" in e]
    for role in sorted(ROLES):
        total = bootstrap_bytes(entries, role, LANGUAGES)
        if total > BOOTSTRAP_BUDGET_BYTES:
            report.error(f"bootstrap entries total {total} bytes for role {role} with all languages, "
                         f"budget {BOOTSTRAP_BUDGET_BYTES}")
    for e in entries:
        size = len(split_frontmatter(e["content"])[1].encode("utf-8"))
        if e.get("load") == "bootstrap" and size > ENTRY_WARN_BYTES:
            report.warn(f"{e['path']}: {size} bytes at bootstrap; consider moving detail to references/")
        if e.get("kind") == "guides" and size > GUIDE_MAX_BYTES:
            report.error(f"{e['path']}: {size} bytes; split guide chapters above {GUIDE_MAX_BYTES}")
        elif e.get("kind") == "guides" and size > GUIDE_WARN_BYTES:
            report.warn(f"{e['path']}: {size} bytes; guide chapters should stay near 6 KB")

    order = ENTRY_KEYS + ("content", "sha256")
    manifest["entries"] = [{k: e[k] for k in order if k in e}
                           | {k: v for k, v in e.items() if k not in order}
                           for e in manifest.get("entries", [])]
    check_confidentiality(root, report)
    validate_schema(root, manifest, report)
    return manifest, report


def stale_outputs(root: Path, pack: dict) -> list[str]:
    """Generated files that differ from what the Markdown sources produce."""
    stale = []
    for rel, expected in (("manifest.json", render(manifest_from_pack(pack))),
                          ("dist/knowledge-pack.json", render(pack))):
        path = root / rel
        if not path.exists() or path.read_text(encoding="utf-8") != expected:
            stale.append(rel)
    return stale


def _validate(node: dict, value, where: str, report: Report) -> None:
    if "const" in node and value != node["const"]:
        report.error(f"schema: {where} must equal {node['const']!r}")
    if "enum" in node and value not in node["enum"]:
        report.error(f"schema: {where} must be one of {node['enum']}")
    kind = node.get("type")
    py = {"object": dict, "array": list, "string": str, "integer": int}.get(kind)
    if py and not isinstance(value, py):
        report.error(f"schema: {where} must be {kind}")
        return
    if "pattern" in node and isinstance(value, str) and not re.search(node["pattern"], value):
        report.error(f"schema: {where} does not match {node['pattern']}")
    if isinstance(value, dict):
        for key in node.get("required", []):
            if key not in value:
                report.error(f"schema: {where}.{key} is required")
        props = node.get("properties", {})
        for key, sub in value.items():
            if key in props:
                _validate(props[key], sub, f"{where}.{key}", report)
            elif node.get("additionalProperties") is False:
                report.error(f"schema: {where}.{key} is not allowed")
    if isinstance(value, list) and "items" in node:
        for i, item in enumerate(value):
            _validate(node["items"], item, f"{where}[{i}]", report)


def validate_schema(root: Path, pack: dict, report: Report) -> None:
    schema = json.loads((root / "schemas/knowledge-pack.schema.json").read_text(encoding="utf-8"))
    _validate(schema, pack, "pack", report)


def render(pack: dict) -> str:
    return json.dumps(pack, indent=2, ensure_ascii=False) + "\n"


def main(argv: list[str]) -> int:
    check_only = "--check" in argv
    pack, report = build(ROOT)
    out = ROOT / "dist/knowledge-pack.json"
    if check_only and not report.errors:
        for rel in stale_outputs(ROOT, pack):
            report.error(f"{rel} is stale (metadata or content changed): run python3 scripts/export.py")
    for w in report.warnings:
        print(f"warning: {w}", file=sys.stderr)
    for e in report.errors:
        print(f"error: {e}", file=sys.stderr)
    if report.errors:
        return 1
    if not check_only:
        (ROOT / "manifest.json").write_text(render(manifest_from_pack(pack)), encoding="utf-8")
        out.parent.mkdir(exist_ok=True)
        out.write_text(render(pack), encoding="utf-8")
    boot = sum(len(split_frontmatter(e["content"])[1].encode())
               for e in pack["entries"] if e["load"] == "bootstrap")
    per_role = ", ".join(f"{r} {bootstrap_bytes(pack['entries'], r, {'go'})}" for r in sorted(ROLES))
    print(f"ok: {len(pack['entries'])} entries, {boot} bootstrap bytes in all; "
          f"per role for a Go project: {per_role}"
          + (" (pack up to date)" if check_only else f"; wrote {out.relative_to(ROOT)}"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
