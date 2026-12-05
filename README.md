**EN** | [VI](README.vi.md)

# Engineering Knowledge

A portable, reusable, and agent-neutral engineering knowledge base for human engineers and AI agents.

Engineering Knowledge provides standardized knowledge, engineering standards, skills, and reusable knowledge templates for Agentic Engineering and other engineering workflows.

## Start here

| Audience | Start with |
| --- | --- |
| Engineers and teams | [Engineering Handbook](handbook/README.md) |
| Claude Code users | [Claude Code guide](handbook/claude-code/README.md) |
| Codex users | [Codex guide](handbook/codex/README.md) |
| Knowledge setup | [Step-by-step integration](handbook/integration/README.md) |
| Agent integrations | [Knowledge manifest](manifest.json) and [portable pack](dist/knowledge-pack.json) |

The handbook is human-facing documentation. It is excluded from the manifest, distribution and automatic agent context loading. Only approved applicable knowledge should be assigned to agents.

## Goals

- Establish a single source of truth for engineering practices.
- Enable consistent engineering outcomes across engineers, agents, and projects.
- Preserve engineering knowledge independently of individuals, repositories, and AI sessions.
- Improve software quality, reliability, security, and maintainability.
- Provide reusable knowledge templates for Agentic Engineering.
- Support selective context loading to reduce unnecessary token consumption.
- Remain independent of AI providers, agent harnesses, and execution platforms.
- Continuously improve engineering practices through verified experience and feedback.

## Principles

- Markdown is the authoritative source.
- JSON is generated for portable distribution and platform integration.
- Knowledge defines what engineers and agents need to know.
- Standards define mandatory engineering rules and constraints.
- Guides define implementation conventions and reference patterns.
- Skills define execution workflows, commands, and verification procedures.
- Lessons capture reusable findings from incidents, defects, and engineering experience.
- Load only the context required for the current role, project, and task.
- Avoid duplicated knowledge, unnecessary instructions, and provider-specific dependencies.
- Never distribute confidential evidence, credentials, or private repository data.

## Layout

| Path | Responsibility |
| --- | --- |
| `handbook/` | Human-facing guidance, excluded from knowledge export. |
| `knowledge/ENGINEERING.md` | Core engineering principles. |
| `knowledge/roles/` | Role definitions and responsibilities. |
| `knowledge/standards/` | Mandatory engineering rules and constraints. |
| `knowledge/guides/` | Reusable implementation patterns with owner-approved examples. |
| `knowledge/profiles/` | Project profiles: stacks, tools and conventions of a project or team. |
| `knowledge/references/` | Technical references and detailed examples. |
| `knowledge/skills/` | Execution workflows and verification procedures. |
| `knowledge/lessons/` | Reusable engineering lessons. |
| `research/` | Sources, methodology, calibration, and engineering decisions. |
| `scripts/` | Validation, generation, and export tooling. |
| `dist/` | Generated knowledge distribution artifacts. |

## Context Loading

Knowledge loading behavior is defined in `manifest.json`.

### Bootstrap

Load essential engineering principles, the agent's role definition, and the standards that apply to that role and the project's languages.

- Use `load: bootstrap`.
- `roles` lists the roles an entry applies to; absent means every role.
- `languages` lists the project languages an entry applies to; absent means language-neutral.
- `status` is `draft` or `approved` for every entry.
- Keep bootstrap content compact: at most 24 KB of document body per role (frontmatter excluded), checked with all languages enabled.
- Consumers that ignore `roles` and `languages` load every bootstrap entry, as before; the fields are additive within `schemaVersion` 1.

### On Demand

Load guides, references, skills, lessons, and project profiles when required by the current task. Guide chapters stay near 6 KB; larger topics are split into parts (for example `05` and `05b`).

- Use `load: on-demand`.
- Select knowledge based on the role, project, technology, and task.
- Load only relevant documents or sections.
- Avoid repeatedly loading unchanged context.

## Knowledge Groups

Knowledge grouping is a view and discovery aid, not a bulk-loading permission.
Each knowledge Markdown file is the **source of truth** for its own primary
`group` and comma-separated `capabilities` in YAML frontmatter.
`manifest.json` defines the nine group IDs and display titles;
`scripts/export.py` copies each file's grouping metadata into
`manifest.json` and `dist/knowledge-pack.json`. Do not hand-edit
per-document grouping fields in generated outputs.

Adding knowledge does not automatically expand the bootstrap prompt.
Group members remain independently selected by role, language, loading policy
and task need. `Available` is not evidence that an agent read the document.

## Document Metadata

Every knowledge document starts with YAML frontmatter, including its group and capabilities. The Markdown file is the single source of truth: `scripts/export.py` copies `title` and `description` into `manifest.json` and `dist/knowledge-pack.json`, and `--check` fails when either file is out of date.

```markdown
---
title: Go engineering standard
description: Go rules for formatting, errors, context, goroutines, logging, error translation, globals and outbound calls.
group: development
capabilities: backend, coding-standards
---
# Go engineering standard
```

| Key | Required | Rule |
| --- | --- | --- |
| `title` | yes | English display name, at most 80 characters, no final period, unique across the knowledge base. |
| `description` | yes | One English sentence of 20 to 200 characters that says what the document covers, beyond the title. |
| `group` | yes | One primary ID from `manifest.json` groups. |
| `capabilities` | yes | Comma-separated, nonempty, unique discovery tags. |
| `name` | skills only, optional | Skill identifier kept for harnesses that load `SKILL.md` files directly. |

- Write one `key: value` per line. Double-quote a value that contains `: ` or ` #`, or starts with a YAML indicator such as `-`, `[` or `*`; quoted values cannot contain `"` or `\`.
- No other keys are allowed. Identity and loading (`id`, `path`, `kind`, `load`, `status`, `roles`, `languages`) stay in `manifest.json`.
- `content` in the pack is the whole file, frontmatter included, and `sha256` hashes it, as in earlier packs. Packs exported before metadata existed have no `title` or `description` and remain valid against the schema (`schemaVersion` 1).

### Adding a Document

1. Create the Markdown file under `knowledge/<kind>/...` with the frontmatter above.
2. Add an entry to `manifest.json` with `id`, `path`, `kind`, `load`, `status`, and `roles` and `languages` when the document does not apply to every role or language. Do not add `title`, `description`, `group`, or `capabilities` by hand; the export copies them from Markdown.
3. Run `python3 scripts/export.py` to regenerate `manifest.json` and `dist/knowledge-pack.json`.
4. Run `python3 scripts/export.py --check` and the unit tests, and commit the Markdown, `manifest.json` and `dist/` together.

## Architecture selection

Record language and architecture in the approved project profile (for example `language: go`, `architecture: modular-monolith`). Select `go-monolith` for modular monoliths and `go-service` for service-oriented projects. Shared standards apply to both. These are profile conventions, not new manifest fields. Discover relevant chapters on demand. Record scoped legacy exceptions with affected rules and justification (GEN-06).

## Agentic Engineering Integration

This repository serves as a reusable knowledge template source for Agentic Engineering.

The integration is designed to support:

- Importing knowledge from the repository or generated knowledge pack.
- Managing knowledge independently of agent providers.
- Associating knowledge with roles, agents, and projects.
- Loading applicable knowledge during agent initialization and task execution.
- Updating imported knowledge from versioned sources.
- Reusing the same knowledge across multiple teams and projects.

Engineering Knowledge owns knowledge content, structure, validation, and distribution.

Agentic Engineering owns knowledge import, management, assignment, context loading, and execution.

Actual capabilities depend on the installed Agentic Engineering version. See the [integration guide](handbook/integration/README.md) and verify against the installed build.

## Continuous Learning

Owner feedback is evaluated by the working agent, not automatically added to the knowledge base. The bootstrap trigger points to the on-demand knowledge-contribution skill. Existing rules are corrected or reused before adding new material; project-only decisions stay in their project.

For an authorized contribution, use a separate source checkout, validate and regenerate the pack, then open a dedicated knowledge PR. Owner review controls promotion and release. Active sessions keep their original revision; future sessions use the synchronized revision. This is a skill-driven workflow, not an implemented automatic Agentic Engineering write-back feature.

The 24 KB per-role bootstrap limit remains unchanged. Lessons and benchmark evidence are not bootstrap material; raw evidence remains private. See the skill for the architecture-review example and no-change outcomes.

## Distribution

Markdown files are the authoritative source.

The generated `dist/knowledge-pack.json` is an offline export of the manifest and Markdown, regenerated by `scripts/export.py`.

- Never manually modify generated distribution artifacts.
- Regenerate the knowledge pack whenever source content changes.
- Validate the knowledge pack before distribution.
- Preserve knowledge identifiers, references, and loading metadata.

## Commands

```sh
python3 scripts/export.py
python3 scripts/export.py --check
python3 -m unittest discover -s scripts -p 'test_*.py'
```

Use `export.py` to validate the sources and regenerate the metadata in `manifest.json` and the knowledge pack.

Use `export.py --check` to verify that the committed `manifest.json` and distribution artifact are up to date.

## Validation

Validation covers:

- Manifest and schema integrity.
- Orphan files and invalid references.
- Markdown code fences.
- Rule identifier format and uniqueness.
- Source citations and decision references.
- Document metadata: frontmatter present, allowed keys, required `title` and `description`, length limits, unique titles.
- Entry applicability: `status`, `roles`, `languages`.
- Per-role bootstrap budget and guide chapter size.
- Decision references in rule citations.
- Generated artifact consistency: `manifest.json` metadata and `dist/knowledge-pack.json`.
- Generic secret patterns.
- Local confidentiality denylist, when available.

Run validation locally before every commit. CI does not have access to the private confidentiality denylist.

## Confidentiality

- Keep confidential research evidence in `research/private/`.
- Never commit or export private research files.
- Never distribute credentials or confidential repository evidence.
- Sanitize engineering examples before publication.
- Maintain source provenance in `research/sources.md`.

## Status

Version 1.0.0 is the owner-approved initial release, calibrated against production Go services. All published knowledge entries are now owner-approved under D-01. Rule keywords retain their original strength; unresolved research decisions remain open. Known review gaps (security CI scope, tooling portability, and runtime loading enforcement) are deferred to subsequent enhancements.

Approved and unresolved engineering decisions are tracked in `research/decisions.md`; the latest independent review is `research/reviews/claude-review.md`.

See `research/sources.md` for provenance and `research/CLAUDE_TASK.md` for calibration methodology.
