---
title: Engineering lessons
description: Owner-approved lessons from reviews and incidents, each with its evidence, corrective rule and approval.
group: learning
capabilities: learning
---
# Engineering lessons
A lesson records a validated finding with its scope, evidence, corrective action and approval. Examples are sanitized; evidence stays in research/private/. Promote a lesson only when the owner has approved the rule it supports. Candidates awaiting approval are listed in research/decisions.md.

| ID | Lesson | Corrective rule | Approval |
| --- | --- | --- | --- |
| L-02 | Skipping failing tests to unblock a release left at least eight skips without issues, including one in an authorization package. Nobody owned turning them back on. | TST-05 | D-30 |
| L-04 | Disabling TLS verification and committing credentials happened in one-line "chore" config commits. Config changes need the same review as code, and secrets never belong in tracked files, sandbox values included. | SEC-05, SEC-06, SEC-11 | D-08, D-32 |
| L-05 | A remote write inside a database transaction, combined with a transport that retries internal errors, can apply a side effect twice or leave it without a local record. Record intent, commit, call with an idempotency key, record the outcome. | DB-10, GO-15 | D-31 |
| L-10 | A service printed its full configuration, secret fields included, at startup in every non-production environment. "Not production" logs are still collected and shared. Secret fields must not be serializable, and configuration is never dumped. | SEC-10 | D-32 |
| L-11 | The same event-consumer loop was copied into several services; in each copy `Close` returned without stopping or waiting for anything, and retries used an uninterruptible sleep. One shared implementation fixes the lifecycle once. | MSG-05, MSG-08, GO-06 | D-31 |
| L-12 | An authorization hotfix changed permission behaviour without updating the permission-matrix test, leaving `main` red and the behaviour change undocumented. Run the tests before reporting and change the tests with the rule. | TST-04, TST-11, SEC-03 | D-30 |
