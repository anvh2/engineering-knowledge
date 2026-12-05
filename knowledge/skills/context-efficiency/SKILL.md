---
title: Context efficient engineering
description: Progressive discovery and scoped tool output with delta handoffs and reproducible verification.
group: development
capabilities: backend, context-efficiency
---
# Context efficient engineering

Discover applicable knowledge before loading; expand only when risks change. Search symbols and paths before reading whole files. Prefer native CLI and existing generators: rg, git diff --stat, scoped git diff, targeted tests and SQL projections. Reuse existing implementations. Filter verbose output while preserving complete evidence and actual exit status; never hide failure behind successful output filters. Handoff changed files, decisions, actionable findings and evidence references rather than full history. Reuse valid live sessions when supported and authorized; preserve isolation and recovery, do not assume cache hits. Prefer deterministic compiler, test and lint checks to inference. Report unknown results (GEN-04, TST-04).

Targeted checks are for investigation and iteration; final delivery still requires applicable GO-10 and TST-11 checks on the final revision. Preserve evidence only in authorized private storage, redact sensitive content before reporting, and never commit raw confidential logs (SEC-04, SEC-10, SEC-11, OBS-04).
