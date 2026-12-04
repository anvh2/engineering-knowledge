# Source registry
Baseline consultation: 2026-11-28. Calibration re-verification: 2026-11-28 (every URL below was fetched and the named sections checked). Original synthesis, not a reproduction or exhaustive audit. Paraphrase only; do not copy upstream text.

## Go
- G1 https://google.github.io/styleguide/go/guide — Style principles (clarity, simplicity).
- G2 https://google.github.io/styleguide/go/decisions — Naming, receiver guidance.
- G4 https://google.github.io/styleguide/go/best-practices — "Error handling > Logging errors"; "Error handling in test helpers"; "Global state"; "Interfaces > Interface ownership and visibility" (this last section confirmed from a summary only).
- U1 https://github.com/uber-go/guide/blob/master/style.md — "Handle Errors Once"; "Don't fire-and-forget goroutines"; "Wait for goroutines to exit"; "Avoid Mutable Globals"; "Exit in Main" / "Exit Once"; resource ownership guidance.
- L1 https://go.dev/wiki/CodeReviewComments — "Goroutine Lifetimes"; "Contexts"; "Interfaces"; "Handle Errors".
- L2 https://pkg.go.dev/cmd/go#hdr-Build_constraints — files with an unsatisfied `//go:build` tag are excluded unless the tag is passed with `-tags`.
- L3 https://go.dev/doc/database/manage-connections — "Setting connection pool properties" (SetMaxOpenConns, SetMaxIdleConns, SetConnMaxLifetime, SetConnMaxIdleTime).

## Review and delivery
- G3 https://google.github.io/eng-practices/review/reviewer/looking-for.html — Design, functionality, complexity, tests.

## Data and messaging
- D1 https://dev.mysql.com/doc/refman/8.4/en/innodb-locking-reads.html — "Locking Reads" (FOR UPDATE); "Locking Read Concurrency with NOWAIT and SKIP LOCKED" (SKIP LOCKED suits queue-like tables, not general transactional work).
- M1 https://microservices.io/patterns/data/transactional-outbox.html — "Solution" (outbox written in the business transaction, relayed separately); "Result context" (relay may publish twice, so consumers must be idempotent).
- A1 https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/ (redirects to builder.aws.com, same article) — "Timeouts"; "Retries and backoff"; "Jitter".
- A2 https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/ — "Retries and semantic equivalence"; "Same client request ID, different intent"; "Late arriving requests".

## Security and operations
- S1 https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html — Least privilege, deny by default, request checks, tests.
- S2 https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html — "1 Introduction" (secrets hardcoded in code and config); "2.7.2 Rotation"; "5.1 Injection of Secrets"; "8 Detection".
- S3 https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html — "Data to exclude".
- S4 https://cheatsheetseries.owasp.org/cheatsheets/Transport_Layer_Security_Cheat_Sheet.html — consulted; it says clients must validate server identity ("Client Certificates and Mutual TLS") but has no section on disabling verification, so SEC-06 remains local proposed policy.
- R1 https://sre.google/sre-book/monitoring-distributed-systems/ — Monitoring and actionable alerts.

## Gaps
- T1 (cited by the TypeScript draft) is not registered yet. The TypeScript standard was not calibrated in this pass.
- Candidates not reviewed: Effective Go, crypto/tls `Config.InsecureSkipVerify` documentation, OWASP SQL Injection Prevention and Unvalidated Redirects cheat sheets, PostgreSQL and SQLite documentation, Kafka consumer documentation, additional SRE chapters.

Record exact versions and license before redistributing upstream text. "Local proposed policy" marks synthesized owner-review candidates, not external mandates.

## Modular monolith extension
Owner-selected synthesis (D-56) uses existing G1, G3, L1 and L2 principles. Additional research candidates not independently re-fetched in this change: https://go.dev/doc/modules/layout (module organization), https://threedots.tech/post/introducing-clean-architecture/ (dependency boundaries).
