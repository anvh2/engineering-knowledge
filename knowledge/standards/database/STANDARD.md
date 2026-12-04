---
title: Database standard
description: Rules for parameterized SQL, transactions, row locks, idempotent writes, migrations, connection pools and remote calls. Includes schema naming and design conventions.
group: data
capabilities: data
---
# Database standard
Status: approved; calibrated 2026-11-28; owner approval D-01. Details: knowledge/references/backend-data/REFERENCE.md.

- DB-01 MUST bind every value through query parameters or the query builder; never interpolate input into SQL text. [Local approved policy D-01] (cal: established)
- DB-02 MUST write the rows of one invariant (state, history or event, outbox) in one transaction. [M1] (cal: established)
- DB-03 MUST validate state transitions atomically using a row lock or a conditional write that checks the expected state/version. Acquire multiple locks in a fixed order (parent before children). [D1] (cal: established)
- DB-04 MAY use `SKIP LOCKED` only for queue-like claims, paired with a lease so a crashed worker's rows return; never for general reads. [D1] (cal: established)
- DB-05 MUST make retried writes safe: an idempotency key enforced by a unique constraint; a repeat returns the original result; the same key with different intent is rejected. [A2] (cal: established)
- DB-06 MUST keep one schema source of truth: versioned migrations reviewed with the code. MUST NOT auto-migrate shared schemas from application start or tests. Down-migration policy: owner decision D-04. [Local approved policy D-01] (cal: mixed)
- DB-07 MUST take connection pool limits (open, idle, lifetime) from configuration with a stated rationale, not constants in code. [L3; Local approved policy D-31] (cal: gap)
- DB-08 SHOULD store money as integer minor units with an explicit currency. [Local approved policy D-01] (cal: established)
- DB-09 MUST treat cache or Redis locks as advisory: correctness relies on a database row lock or conditional write that rejects a stale writer. A lease check before commit narrows the race but does not close it. [Local approved policy D-01] (cal: mixed)
- DB-10 MUST NOT call another service or publish a message inside a database transaction: record intent in the transaction, make the call with an idempotency key, record the outcome, and reconcile ambiguous results. Prefer a transactional outbox for events. [M1, A2; Local approved policy D-31] (cal: gap)
- DB-11 MUST give every migration a unique version and validate the full migration set against an empty database in CI. [Local approved policy D-31] (cal: gap)

## Schema naming and design

Naming and identifier conventions apply to new schema and contracts; preserve existing contracts unless migration is in scope (GEN-06).

- DB-12 SHOULD use lowercase snake_case identifiers, plural table names, singular column names, `id` for primary keys and `<entity>_id` for foreign keys (role-qualified where necessary). Junction tables name both entities, e.g. `project_repositories`. Avoid reserved words and redundant prefixes. [Local approved policy D-01]
- DB-13 SHOULD prefer explicit `status` values for entity lifecycle rather than boolean flags such as `is_active`, `is_deleted` or `is_completed`. Reserve booleans for genuinely binary attributes such as `allow_marketing_emails`. Name timestamps with `_at` (UTC), dates with `_date`, and quantities with explicit units where ambiguous (e.g. `duration_ms`). [Local approved policy D-01]
- DB-14 SHOULD name indexes `idx_<table>_<columns>`, unique constraints `uq_<table>_<columns>`, foreign keys `fk_<table>_<column>`, and checks `chk_<table>_<purpose>`. Respect engine identifier limits and implicit indexes; document exceptions. [Local approved policy D-01]
- DB-15 MUST define keys, foreign keys, deletion policy, nullability, defaults and uniqueness. Default internal entities to auto-increment 64-bit integer primary keys. Prefer Snowflake public IDs for high-write, time-ordered entities; use UUID public IDs for independent generation, offline synchronization or opaque identifiers. Name public identifiers `uid`, unique and non-null: 64-bit integer for Snowflake, native UUID type where supported or a string representation otherwise. Foreign keys reference internal primary keys. Serialize 64-bit public IDs as strings for JavaScript clients. [Local approved policy D-36]
- DB-16 SHOULD use relational columns for identity, relationships, lifecycle and frequently queried fields; reserve typed JSON for flexible metadata or immutable configuration snapshots. Define audit timestamps and revision/CAS where required by concurrency. Do not add soft deletion without a retention requirement. [Local approved policy D-01]
- DB-17 SHOULD design indexes from actual query predicates, ordering and selectivity; document composite index order and avoid redundant indexes. [Local approved policy D-01]
- DB-18 SHOULD name migration files with the project's version format and a descriptive snake_case action (e.g. `004_create_agents.sql`). Edit unreleased migrations in an unmerged PR only if never applied to a shared environment. Otherwise add a new migration; document compatibility, backfill and recovery. [Local approved policy D-01]
- DB-19 SHOULD use `username` rather than `handle` for user-facing account and agent identifiers, consistently across schema, backend contracts, frontend and mentions. Keep stable primary IDs separate from usernames. [Local approved policy D-36]
- DB-20 MUST use UPPER_SNAKE_CASE enum values consistently in database, API and business logic; translate display labels only in UI. [Local approved policy D-36]
- DB-21 MUST name JSON columns by business meaning without a `_json` suffix. [Local approved policy D-36]
- DB-22 SHOULD prefer golang-migrate for new Go services without established migration tooling; reuse existing tooling (GEN-06). [Local approved policy D-21]
- DB-23 MUST comment every new or changed table, column and explicit index in versioned schema changes: table purpose and example record; column meaning and example value (units/null semantics where relevant); index purpose and example predicate. JSON column comments include valid sample JSON and key meanings. Use native comments where supported, otherwise versioned migration comments or schema documentation. Use synthetic data only (SEC-04, SEC-11). [Local approved policy D-35]
- DB-24 MUST keep a service's versioned migrations under `db/migrations/` (retain the existing directory only with an approved scoped exception, GEN-06). [Local approved policy D-42]

Examples and engine-specific adaptations: [Schema Design and Naming](../../guides/database/schema-design.md).

Verification: inspect table/column/index comments, sample values and JSON examples (DB-23); identify the primary/public ID strategy, nullability, uniqueness, deletion behavior, and index predicates; name each transaction boundary and lock order; show the unique constraint behind each idempotency key and the CI job that applies migrations to an empty database.
