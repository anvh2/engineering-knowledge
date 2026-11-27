---
name: code-review
description: Review a diff for correctness, security, tests and maintainability, with a backend risk pass for Go services.
---
Inspect the diff and the code around it; verify behavior, tests, risks and documentation; report findings with file references, impact and severity (REV-03).

Backend risk pass (REV-04), ask for each changed path:
1. Transactions: are all rows of one invariant written in one transaction? Is the transition validated after the row lock, in a fixed lock order? (DB-02, DB-03)
2. Retries: what makes a repeat safe? Is there a unique constraint behind the key? (DB-05)
3. Messages: where is the ack point; what happens to a poison or undecodable message; is the handler idempotent? (MSG-01, MSG-03, MSG-04)
4. Concurrency: who owns each goroutine, what stops it, who waits for it? Does per-message work use the session context? (GO-05, GO-06, MSG-05)
5. Errors: logged once, translated once at the boundary, no internal text to clients? (GO-11, GO-13)
6. Security: authorization on object ownership; callbacks verified before trust; redirects from stored values; no secrets or `skip_*_verify: true` in tracked config. (SEC-02, SEC-05 to SEC-08)
7. Tests: do new skips carry a reason and issue; do infra tests stay behind a tag; do state machines have allowed and forbidden cases? (TST-05 to TST-07)
8. Docs: do README commands, routes and paths still exist? (ARC-06)
9. Outbound calls: is there a deadline? Is any remote write or publish inside a transaction? Does the write carry an idempotency key, and are retries limited to transient codes? (GO-15, DB-10)
10. Caches and untrusted files: does each cache key include every input that changes the result, including the caller's scope? Are downloads and archives bounded? (SEC-09)
11. Shared objects: does any service, processor or handler built at startup write to its own fields during a request? (GO-16)

Report what you could not verify. Mark local preferences (GO-14, DEL-05) as suggestions, not blockers.
