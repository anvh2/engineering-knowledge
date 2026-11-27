# Engineering Knowledge
Portable, agent-neutral engineering knowledge. Version 0.3.0 is a draft: the industry baseline calibrated against two production Go services, awaiting owner approval (research/decisions.md). Markdown is authoritative; JSON is generated for offline distribution. Agentic Engineering import is not implemented yet.

## Layout
- `knowledge/ENGINEERING.md`, `roles/`, `standards/` — compact rules loaded at agent bootstrap (`load: bootstrap` in manifest.json, budget 24 KB in total).
- `knowledge/guides/` — team handbooks. `guides/go-service/` covers layout, entry points, handlers, services, persistence, errors and logging, messaging and jobs, concurrency, testing and delivery, each practice tagged Keep, Adopt, Avoid or Decide.
- `knowledge/references/`, `skills/`, `lessons/` — detail, examples and procedures loaded on demand (`load: on-demand`).
- `research/` — sources, methodology, sanitized calibration summary and open decisions. `research/private/` is git-ignored and holds confidential evidence and the confidentiality denylist; never commit or export it.

## Commands
```sh
python3 scripts/export.py          # validate and regenerate dist/knowledge-pack.json
python3 scripts/export.py --check  # validate and fail if the committed pack is stale
python3 -m unittest discover -s scripts -p 'test_*.py'
```
Validation covers manifest and schema, orphan files, code fences, rule ID format and uniqueness, citations against research/sources.md, references to rules and decisions, the bootstrap size budget, generic secret patterns, and the local denylist when present. Run it locally before every commit: CI does not have the private denylist.

See research/sources.md for provenance and research/CLAUDE_TASK.md for calibration. Never distribute private repository evidence or credentials.
