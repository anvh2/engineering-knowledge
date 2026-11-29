"""Deterministic knowledge audit; semantic review remains a human/AI task."""
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit

from export import ROOT, RULE_LINE, Report, build

LINK = re.compile(r"\]\(([^\s)]+)\)")
APPROVAL = re.compile(r"Local approved policy (D-\d{2}(?:,\s*D-\d{2})*)")


def audit(root: Path, pack: dict, report: Report) -> None:
    approved = set()
    active = False
    for line in (root / "research/decisions.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            active = line.startswith("## Approved by the owner")
        if active:
            match = re.match(r"^\| (D-\d{2}) \|", line)
            if match:
                approved.add(match.group(1))
    seen = {}
    for entry in pack["entries"]:
        rel = entry["path"]
        fenced = False
        for n, line in enumerate(entry["content"].splitlines(), 1):
            if line.lstrip().startswith("```"):
                fenced = not fenced
                continue
            if fenced:
                continue
            for target in LINK.findall(line):
                url = urlsplit(target)
                if url.scheme or url.netloc or not url.path:
                    continue
                path = (root / rel).parent / unquote(url.path)
                if not path.resolve().is_relative_to(root.resolve()) or not path.exists():
                    report.error(f"{rel}:{n}: broken local link {target}")
            rule = RULE_LINE.match(line)
            if not rule:
                continue
            for refs in APPROVAL.findall(line):
                for ref in re.findall(r"D-\d{2}", refs):
                    if ref not in approved:
                        report.error(f"{rel}:{n}: policy cites unapproved decision {ref}")
            if "Local approved policy" in line and not APPROVAL.search(line):
                report.error(f"{rel}:{n}: approved policy lacks decision ID")
            normalized = " ".join(re.sub(r"\s*\[[^\]]+\].*$", "", rule.group(4)).lower().split())
            if normalized in seen:
                report.warn(f"{rel}:{n}: repeated rule wording; first at {seen[normalized]}")
            seen[normalized] = f"{rel}:{n}"


def main() -> int:
    pack, report = build(ROOT)
    if not report.errors:
        audit(ROOT, pack, report)
    for warning in report.warnings:
        print(f"warning: {warning}")
    for error in report.errors:
        print(f"error: {error}", file=sys.stderr)
    print(f"audit: {len(report.errors)} errors, {len(report.warnings)} warnings")
    return int(bool(report.errors))


if __name__ == "__main__":
    sys.exit(main())
