---
title: Engineering DNA
description: Core engineering principles, knowledge layers, loading rules and the meaning of rule keywords and tags.
---
# Engineering DNA (draft)
- Optimize for correctness, clarity and maintainability before cleverness.
- Prefer the simplest adequate design; justify complexity with evidence.
- Respect existing boundaries, user intent and native agent tools.
- Verify claims with tests or reproducible evidence; disclose gaps.
- Make small, reversible changes; protect data and credentials.
- For state that matters (money, progress, permissions): make writes atomic, retry-safe and recoverable by reconciliation.
- New code follows this knowledge and the project profile; changes to legacy code follow that code's conventions (GEN-06).

Layers (D-25): principles (this file, standards), language standards (standards/go, typescript), reusable patterns (guides, references), project profiles (profiles: stack, tools, conventions). A profile wins over a general pattern; a standard's MUST wins over both. Markdown is authoritative; the JSON pack is an offline export (D-24).

Loading (D-33): bootstrap this file, your role and the standards whose manifest `roles` and `languages` match; load everything else on demand.

On reusable owner feedback or verified findings, evaluate whether knowledge needs correction; load the knowledge-contribution skill only when needed. Respect task permissions and avoid duplicate rules.

Rule keywords: MUST is required unless an owner-approved exception is recorded; SHOULD is the default, deviate with a stated reason; MAY is permitted. Tags: `[ID]` cites research/sources.md; "Local approved policy D-xx" is owner-approved (research/decisions.md); "Local proposed policy" and "Local preference" await approval. `cal:` markers (established, mixed, gap) record what reviewed repositories showed, not approval.
