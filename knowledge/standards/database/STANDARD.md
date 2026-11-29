---
title: Database standard
description: Rules for parameterized SQL, transactions, row locks, idempotent writes, migrations, connection pools and remote calls. Includes schema naming and design conventions.
group: data
capabilities: data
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

## Schema naming and design

Rules DB-12–DB-14 and DB-16–DB-18 are proposed. Rules DB-15 and DB-19–DB-22 are owner-approved; document approval does not promote the entire draft standard.

- DB-12 SHOULD use lowercase snake_case identifiers, plural table names, singular column names, `id` for primary keys and `<entity>_id` for foreign keys (role-qualified where necessary). Junction tables name both entities, e.g. `project_repositories`. Avoid reserved words and redundant prefixes. [Local proposed policy]
- DB-13 SHOULD prefer explicit `status` values for entity lifecycle rather than boolean flags such as `is_active`, `is_deleted` or `is_completed`. Reserve booleans for genuinely binary attributes such as `allow_marketing_emails`. Name timestamps with `_at` (UTC), dates with `_date`, and quantities with explicit units where ambiguous (e.g. `duration_ms`). [Local proposed policy]
- DB-14 SHOULD name indexes `idx_<table>_<columns>`, unique constraints `uq_<table>_<columns>`, foreign keys `fk_<table>_<column>`, and checks `chk_<table>_<purpose>`. Respect engine identifier limits and implicit indexes; document exceptions. [Local proposed policy]
- DB-15 MUST define keys, foreign keys, deletion policy, nullability, defaults and uniqueness. Default internal entities to auto-increment 64-bit integer primary keys. Prefer Snowflake IDs for high-write, time-ordered entities; use UUID public IDs for independent generation, offline synchronization or opaque identifiers. Name public identifiers `uid`, unique and non-null: `BIGINT` for Snowflake, `VARCHAR(64)` for UUID. Foreign keys reference internal primary keys. Serialize 64-bit public IDs as strings for JavaScript clients. [Local approved policy]
- DB-16 SHOULD use relational columns for identity, relationships, lifecycle and frequently queried fields; reserve typed JSON for flexible metadata or immutable configuration snapshots. Define audit timestamps and revision/CAS where required by concurrency. Do not add soft deletion without a retention requirement. [Local proposed policy]
- DB-17 SHOULD design indexes from actual query predicates, ordering and selectivity; document composite index order and avoid redundant indexes. [Local proposed policy]
- DB-18 SHOULD name migration files with the project's version format and a descriptive snake_case action (e.g. `004_create_agents.sql`). Edit migrations introduced by an unmerged PR directly rather than adding corrective migration files. Preserve released migrations and migrations applied to official environments; document compatibility, backfill and recovery. [Local proposed policy]
- DB-19 SHOULD use `username` rather than `handle` for user-facing account and agent identifiers, consistently across schema, backend contracts, frontend and mentions. Keep stable primary IDs separate from usernames. [Local approved policy]
- DB-20 MUST use UPPER_SNAKE_CASE enum values consistently in database, API and business logic; translate display labels only in UI. [Local approved policy]
- DB-21 MUST name JSON columns by business meaning without a `_json` suffix. [Local approved policy]
- DB-22 SHOULD prefer golang-migrate for new Go projects; reuse established migration tooling in existing projects. [Local approved policy]
- DB-23 MUST document every new or changed table, column, and explicitly defined index in versioned schema changes. Table comments explain the purpose and give a synthetic example record; every column comment explains its meaning and gives an example value, including units or null semantics when relevant; index comments explain the query or constraint and an example predicate. For JSON columns, provide a valid representative JSON value and explain its keys. Prefer native database comments where supported, otherwise use comments in migrations or a version-controlled schema reference. Examples MUST NOT contain real credentials, personal or production data. [Local approved policy D-35]

Examples and engine-specific adaptations: [Schema Design and Naming](../../guides/go-service/05c-schema-design.md).

Verification: inspect table/column/index comments, sample values and JSON examples (DB-23); identify the primary/public ID strategy, nullability, uniqueness, deletion behavior, and index predicates; name each transaction boundary and lock order; show the unique constraint behind each idempotency key and the CI job that applies migrations to an empty database.
