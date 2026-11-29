---
title: Delivery standard
description: Rules for focused changes, verification evidence, CI configuration, commit messages and vulnerability and secret scans.
group: operations
capabilities: ci-cd, delivery
---
# Delivery standard
Status: approved; calibrated 2026-11-28; owner approval D-01.

- DEL-01 SHOULD keep changes focused and reviewable; split large rewrites into increments that each build and pass tests. [G3] (cal: mixed)
- DEL-02 MUST preserve unrelated user changes and respect repository authorization for publishing or merging. [Local approved policy D-01]
- DEL-03 MUST record verification evidence (commands and actual results) and remaining risks in the delivery report (TST-04). [Local approved policy D-30]
- DEL-04 SHOULD keep CI-enforced lint and test configuration in the repository, or reproducible locally with one documented command. [Local approved policy D-01] (cal: gap)
- DEL-05 SHOULD write commit messages that state why, with a body for non-trivial changes and the tracker ID when the team uses one; the team's exact format is in the project profile. [Local preference; D-01] (cal: mixed)
- DEL-06 MUST run a secret scanner and language-appropriate vulnerability checks (for Go, `govulncheck`) in CI and resolve or record each finding before merge. [Local approved policy D-32] (cal: gap)

Verification: inspect final diff and CI results; document rollout and rollback for risky changes, including config and migration order.
