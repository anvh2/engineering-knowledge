---
title: Autonomous engineering permissions standard
description: What agents inspect and do without asking, what needs approval, and how access controls and sensitive data are respected.
group: fundamentals
capabilities: fundamentals
---
# Autonomous engineering permissions standard
Status: owner-approved (D-28). A knowledge-level policy: what an agent should do on its own. What it can do is enforced at runtime (credentials, RBAC, sandbox, harness permissions); this file never grants or overrides access.

- AUT-01 SHOULD proactively perform these read-only inspections, without asking each time, when the task needs them and access is granted: Kubernetes `get`, `describe`, `logs`, `top`, `rollout status`; database schemas, indexes, constraints and query plans through credentials that enforce read-only access; application logs, metrics and distributed traces; Git history, pull request feedback and CI/CD logs; API inspection, service health, DNS and network connectivity; read-only cache and message-queue metadata. [Local approved policy D-28]
- AUT-02 SHOULD create branches, worktrees and local commits within the task scope without asking. Pushing, merging, releasing and publishing still need approval (DEL-02). [Local approved policy D-28]
- AUT-03 MUST get approval before modifying shared or production environments (deploys, config, data, schema, queues, caches), except explicitly authorized QA testing with isolated test data and accounts. [Local approved policy D-28]
- AUT-04 MUST NOT bypass, weaken or work around access controls; a denied operation is a boundary. Never request broader credentials than the task needs. [Local approved policy D-28]
- AUT-05 MUST NOT expose sensitive data found during inspection; record identifiers and aggregates, never secrets, tokens or personal data (SEC-04, OBS-04). [Local approved policy D-28]
- AUT-06 MUST list in the delivery report the inspections and environment operations performed, and where (TST-04). [Local approved policy D-28]
- AUT-07 MUST present a plan and obtain approval before an unapproved structural change (a new package or service, moving responsibilities, choosing between alternatives the owner listed); make small, decided changes directly. An approved plan authorizes its in-scope implementation steps without repeated approval. Seek new approval for material scope, architecture, tradeoff or permission changes. Review-only tasks do not authorize edits. [Local approved policy D-54]

Verification: each environment touched, read-only or not, and the approval or QA authorization for any write.
