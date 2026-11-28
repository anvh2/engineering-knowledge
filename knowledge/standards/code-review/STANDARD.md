---
title: Code review standard
description: Rules for review priorities, concurrency scrutiny, actionable findings with evidence and the backend risk pass.
group: quality
capabilities: quality
---
# Code review standard
Status: draft; calibrated 2026-11-28; approval tags per ENGINEERING.md.

- REV-01 SHOULD assess design fit, functional correctness, complexity and test effectiveness before stylistic preferences. [G3]
- REV-02 SHOULD examine concurrency risks and request demonstrations for behavior difficult to verify from the diff. [G3]
- REV-03 MUST identify actionable findings with evidence, impact and location; distinguish blockers from suggestions. [Local proposed policy]
- REV-04 SHOULD run the code-review skill's backend risk pass on every service change. [Local proposed policy]

Verification: inspect surrounding code, not only changed lines; state unverified behavior explicitly.
