---
title: Code review standard
description: Rules for review priorities, concurrency scrutiny, actionable findings with evidence and the backend risk pass.
group: quality
capabilities: quality
---
# Code review standard
Status: approved; calibrated 2026-11-28; owner approval D-01.

- REV-01 SHOULD assess design fit, functional correctness, complexity and test effectiveness before stylistic preferences. [G3]
- REV-02 SHOULD examine concurrency risks and request demonstrations for behavior difficult to verify from the diff. [G3]
- REV-03 MUST identify actionable findings with evidence, impact and location; distinguish blockers from suggestions. [Local approved policy D-01]
- REV-04 SHOULD run the code-review skill's backend risk pass on every service change. [Local approved policy D-01]

Verification: independently inspect the diff, affected contracts and risk paths; verify evidence provenance and scope (TST-04, TST-11). Reuse valid checks, run missing or suspect checks, and escalate critical or uncertain changes. On retry review the delta and invalidated evidence; retain prior findings until resolved. Do not repeat full regression unless risk or project policy requires it. State unverified behavior explicitly.
