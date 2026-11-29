---
title: Database transactions and migrations
description: Engine-independent transaction boundaries, lock ordering, processing leases and safe schema migrations.
group: data
capabilities: data
---
# Database Transactions and Migrations

## Transactions

Follow DB-02, DB-03 and DB-10. Bind all participating writes to the same transaction; persist outbox records atomically with business changes (MSG-02). Roll back on failure; publish after commit.

## Locks (DB-03, DB-04, DB-09)

- Lock parent rows first, then child rows in ascending ID order, consistently across all writers of the aggregate.
- Follow DB-03 for concurrent mutations.
- Where supported, use `FOR UPDATE SKIP LOCKED` only for queue claims; claim work and persist its lease in one short transaction.
- Use Redis locks only to reduce contention; never rely on them alone for consistency.

## Processing Records

- Use explicit processing states: `READY`, `PROCESSING`, `SUCCESS`, `FAILED`.
- Persist processing start time or lease expiration; claim work atomically.
- Set a terminal status on every completed or permanently failed path.
- Recover expired processing records through scheduled jobs; make retries and recovery idempotent.
- Validate replacement data before deleting existing records; perform replacement writes atomically.
- Allow partial batch success only when progress is persisted and retries are safe.
- Use a claim token or version to identify the current owner; reject completion from workers that lost the claim.

## Migrations (DB-06, DB-11, DB-18, D-04)

- Use uniquely versioned files (DB-11).
- Follow the repository's up/down policy (D-04 is open).
- Follow DB-18 for migration immutability.
- Follow DB-23; document backfill requirements and keep schema qualification consistent.
- Align application validation limits with database column constraints.
- Never use ORM auto-migration against shared databases.
- Apply the full migration set to an empty database in CI, and the actual migration files in integration tests.
- Review locking and execution costs before migrating large tables.
- For incompatible changes use expand, backfill, contract , with an idempotent `--dry-run` backfill job; record the rollout stage in the pull request.

For schema naming and design, see [Schema Design](schema-design.md). Use the project's version format and descriptive action names (DB-18). Test supported upgrades as well as fresh databases; document recovery and any irreversible data changes.

