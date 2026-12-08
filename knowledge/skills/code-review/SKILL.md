---
name: code-review
title: Code review skill
description: Review a diff for correctness, security, tests and maintainability, with a backend risk pass for Go services.
group: quality
capabilities: quality
---
Inspect the diff and the code around it; verify behavior, tests, risks and documentation; report findings with file references, impact and severity (REV-03). Judge legacy code against its own conventions and new code against this knowledge and the project profile (GEN-06).

Start with the exact revision, diff and prior findings. Check developer evidence independently against changed paths and impacted dependencies; rerun missing, invalid or risk-critical checks unless policy requires more. Example: a documentation-only retry can reuse unchanged runtime tests, but must validate new docs and bind acceptance to the new revision. A migration or authorization change needs negative/integration checks and escalation if impact is uncertain. Do not silently refactor unrelated code.

Backend risk pass (REV-04), ask for each changed path:
1. Transactions: are all rows of one invariant written in one transaction? Is the transition validated after the row lock, in a fixed lock order? (DB-02, DB-03)
2. Retries: what makes a repeat safe? Is there a unique constraint behind the key? (DB-05)
3. Messages: where is the ack point; what happens to a poison or undecodable message; is the handler idempotent; does it use the shared consumer and does `Close` wait? (MSG-01, MSG-03 to MSG-05, MSG-08)
4. Concurrency: who owns each goroutine, what stops it, who waits for it? Any fire-and-forget goroutine on a request path? Does per-message work use the session context? (GO-05, GO-06, MSG-05)
5. Errors: logged once where they originate or are translated, translated in the service, checked with flat `if`, no internal text to clients? (GO-11, GO-13, GO-18, ARC-09)
6. Security: authorization on object ownership; callbacks verified before trust; redirects from stored values; no secrets, personal data, config dumps or `skip_*_verify: true` in tracked files; no globally disabled security lint. (SEC-02, SEC-05 to SEC-08, SEC-10 to SEC-12)
7. Tests: do new skips carry a reason and issue; do infra tests sit behind a build tag; are test directories tracked; do state machines have allowed and forbidden cases; are mocks generated? (TST-05 to TST-08, TST-13)
8. Docs: do README commands, routes and paths still exist? (ARC-06)
9. Outbound calls: is there a deadline? Is any remote write or publish inside a transaction? Does the write carry an idempotency key, and are retries limited to transient codes? (GO-15, DB-10)
10. Caches and untrusted files: does each cache key include every input that changes the result, including the caller's scope? Are downloads and archives bounded? (SEC-09)
11. Shared objects: does any service, processor or handler built at startup write to its own fields during a request? (GO-16)
12. Database setup: are pool limits configurable, migration versions unique, and all changed tables/columns/indexes documented with synthetic values and JSON examples? (DB-07, DB-11, DB-23)
13. Evidence: does the change report the commands run and their results, including race tests? (TST-04, TST-12)

Report what you could not verify. Mark local preferences (GO-14, DEL-05) as suggestions, not blockers.
