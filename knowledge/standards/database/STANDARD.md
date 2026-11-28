---
title: Database standard
description: Rules for parameterized SQL, transactions, row locks, idempotent writes, migrations, connection pools and remote calls.
group: persistence
capabilities: persistence
---
# Database standard
Status: draft; calibrated 2026-11-28; approval tags per ENGINEERING.md. Details: knowledge/references/backend-data/REFERENCE.md.

- DB-01 MUST bind every value through query parameters or the query builder; never interpolate input into SQL text. [Local proposed policy] (cal: established)
- DB-02 MUST write the rows of one invariant (state, history or event, outbox) in one transaction. [M1] (cal: established)
- DB-03 MUST validate a state transition after taking the row lock (`SELECT ... FOR UPDATE`) in the transaction that writes it, and take multiple locks in one fixed order (parent before children). [D1] (cal: established)
- DB-04 MAY use `SKIP LOCKED` only for queue-like claims, paired with a lease so a crashed worker's rows return; never for general reads. [D1] (cal: established)
- DB-05 MUST make retried writes safe: an idempotency key enforced by a unique constraint; a repeat returns the original result; the same key with different intent is rejected. [A2] (cal: established)
- DB-06 MUST keep one schema source of truth: versioned migrations reviewed with the code. MUST NOT auto-migrate shared schemas from application start or tests. Down-migration policy: owner decision D-04. [Local proposed policy] (cal: mixed)
- DB-07 MUST take connection pool limits (open, idle, lifetime) from configuration with a stated rationale, not constants in code. [L3; Local approved policy D-31] (cal: gap)
- DB-08 SHOULD store money as integer minor units with an explicit currency. [Local proposed policy] (cal: established)
- DB-09 MUST treat cache or Redis locks as advisory: correctness relies on a database row lock or conditional write that rejects a stale writer. A lease check before commit narrows the race but does not close it. [Local proposed policy] (cal: mixed)
- DB-10 MUST NOT call another service or publish a message inside a database transaction: record intent in the transaction, make the call with an idempotency key, record the outcome, and reconcile ambiguous results. Prefer a transactional outbox for events. [M1, A2; Local approved policy D-31] (cal: gap)
- DB-11 MUST give every migration a unique version and validate the full migration set against an empty database in CI. [Local approved policy D-31] (cal: gap)

Verification: name the transaction boundary and lock order for each write path; show the unique constraint behind each idempotency key; show the CI job that applies migrations to an empty database.
