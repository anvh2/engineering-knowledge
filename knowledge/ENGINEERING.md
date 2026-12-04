---
title: Engineering DNA
description: Core engineering principles, knowledge layers, loading rules and the meaning of rule keywords and tags.
group: fundamentals
capabilities: fundamentals
---
# Engineering DNA
- Optimize for correctness, clarity and maintainability before cleverness.
- Prefer the simplest adequate design; justify complexity with evidence.
- Respect existing boundaries, user intent and native agent tools.
- Verify claims with tests or reproducible evidence; disclose gaps.
- Format changed code using the repository's language formatter before committing; limit unrelated formatting changes (GEN-06).
- Make small, reversible changes; protect data and credentials.
- For state that matters (money, progress, permissions): make writes atomic, retry-safe and recoverable by reconciliation.
- Existing code is not legacy by default. Apply current standards within scope; only approved scoped exceptions permit nonconforming conventions (GEN-06).
- Discover before loading, search before reading, filter output without losing evidence, and reuse existing implementations. Prefer deterministic checks to inference.

Layers (D-25): principles (this file, standards), language standards (standards/go, typescript), reusable patterns (guides, references), project profiles (profiles: stack, tools, conventions). Security, correctness, data integrity and authorization are non-bypassable. Applicable MUST rules take precedence over approved task targets, profiles, guides and existing conventions, except explicitly permitted approved exceptions. Approved task targets determine scope; profiles select compatible patterns. Existing code and README descriptions are evidence, not authority to override an approved target. Report unresolved conflicts and obtain a decision before affected changes. GEN-06 separates scope control from approved legacy exceptions. Select one authoritative layout guide per application from its approved architecture profile: modular-monolith selects go-monolith; service-oriented selects go-service. Other chapters may be referenced only where compatible. If architecture is unknown, inspect and report uncertainty; do not restructure by inference. Markdown is authoritative; the JSON pack is an offline export (D-24).

Loading (D-33): bootstrap only entries marked bootstrap whose roles and languages match. Before work, discover and read applicable on-demand standards and guides using the compact index; expand scope when new risks arise. Groups organize discovery, not bulk loading. For consequential changes record the selected architecture, applicable rules actually read, approved exceptions and verification evidence; keep this compact.

On reusable owner feedback or verified findings, evaluate whether knowledge needs correction; load the knowledge-contribution skill only when needed. Respect task permissions and avoid duplicate rules.

Rule keywords: MUST is required unless an owner-approved exception is recorded; SHOULD is the default, deviate with a stated reason; MAY is permitted. Tags: `[ID]` cites research/sources.md; "Local approved policy D-xx" is owner-approved (research/decisions.md); "Local preference" identifies an approved non-binding preference; open research decisions remain unresolved. `cal:` markers (established, mixed, gap) record what reviewed repositories showed, not approval.
