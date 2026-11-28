---
name: knowledge-contribution
title: Knowledge contribution skill
description: Turn reusable owner feedback and verified experience into small reviewed knowledge contributions without growing bootstrap context unnecessarily.
group: learning
capabilities: learning
---
# Continuous learning

Use only when explicit owner feedback or a verified finding may improve reusable engineering knowledge. Respect the current task's read-only scope and AUT permissions; a request to review is not permission to write or push.

1. Apply the feedback to the project if authorized. Separate observation, verified cause, hypothesis and owner decision.
2. Search the source manifest descriptions and only relevant rules, guides or lessons. If the rule already exists, fix compliance or discovery rather than duplicating it. If feedback is project-specific, keep it in that project. Product defects belong in the product repository.
3. Prefer a small correction or replacement to an existing document. Use a guide for a reusable pattern, a profile for team conventions, a skill for a procedure, and a lesson for a validated finding with a distinct corrective action. Record unapproved candidates in research/decisions.md; promote only after owner approval. Do not create a lesson for every task.
4. Keep the bootstrap budget at 24 KB per role with all languages enabled. Do not add bootstrap entries for lessons, evidence or contribution workflows. Keep lessons concise (target 150 words or less); consolidate duplicates and remove superseded guidance while preserving provenance. Read only relevant on-demand sections, and reuse unchanged context within the session. A byte budget is not a token measurement.
5. Record a candidate with observation, scope, evidence reference, root cause (or unknown), corrective rule, validation and approval status. Keep raw logs, private paths, code and confidential evidence out of tracked files and exports; use sanitized summaries only. Never invent evidence.
6. Resolve the canonical source repository and revision from trusted configuration. Use a separate authorized clone or worktree, never the read-only materialized snapshot. Check current source for conflicts. If access or permission is missing, report the blocker and offer a local proposal; do not bypass controls.
7. For authorized contributions, edit Markdown and manifest entry identity/loading metadata as needed. Run the existing exporter, its check mode and unit tests; review the diff and confidentiality checks. Commit and push a dedicated branch and open a separate knowledge PR. Report source revision, changed rules, bootstrap size delta, verification and PR URL. Never self-approve, merge or release without owner authorization. Keep active session knowledge pinned; refresh future sessions after an approved change is synchronized.

## Example: architecture review

A Go desktop architecture review proposes a layout inconsistent with the applicable guide. A subsequent review explicitly reads the layout and profile and explains platform deviations. This supports checking guide discovery and compliance, not a claim that one provider is superior. The cause of the first deviation is unknown. Existing layout rules already cover the corrective action, so no duplicate standard or lesson is needed. Keep a sanitized benchmark summary outside the exported knowledge and repeat the same task against the same revision to validate improvements.

## Completion

Report one outcome: no reusable change, project-only change, candidate awaiting approval, or knowledge PR. Do not claim a contribution was pushed or validated without evidence.
