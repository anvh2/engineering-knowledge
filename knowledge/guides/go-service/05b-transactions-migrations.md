---
title: "Persistence: transactions, locks and migrations"
description: Transaction boundaries, lock ordering, leased processing records and migration rules.
group: data
capabilities: data
---
# 5b. Persistence: Transactions, Locks and Migrations

## Transactions (DB-02, DB-10)

```go
err := s.store.WithTransaction(ctx, func(tx store.Store) error {
    enrollment, err := tx.Enrollments().FindByIDForUpdate(ctx, id)
    if err != nil {
        return err
    }

    if err := enrollment.Transit(models.EnrollmentEnded); err != nil {
        return err
    }

    if err := tx.Enrollments().UpdateStatus(ctx, enrollment.ID, enrollment.Status); err != nil {
        return err
    }

    return tx.Outbox().Append(ctx, event.EnrollmentEnded(enrollment))
})
if errors.Is(err, models.ErrInvalidEnrollmentTransition) {
    return errs.ErrEnrollmentNotActive
}
if err != nil {
    logger.Error(err, "Store.WithTransaction")
    return err
}
```

- Services define transaction boundaries; stores execute transactions.
- Use only the transaction-scoped store inside the callback; bind every participating repository to the same transaction.
- Inside the callback, return errors; the service logs and translates once after the transaction (GO-11, GO-18).
- Roll back on callback failure or panic; propagate the original failure without redundant wrapping.
- Keep transactions short; network calls, publishing and slow work happen outside (DB-10).
- Pass transaction-scoped stores explicitly to participating methods; never open an independent transaction inside a transaction flow.
- Never close shared connections from transaction-scoped stores.
- Persist outbox records in the same transaction as business changes; publish only after commit (MSG-02).

## Locks (DB-03, DB-04, DB-09)

- Lock parent rows first, then child rows in ascending ID order, consistently across all writers of the aggregate.
- Use row-level locks or conditional updates for concurrent mutations.
- Use `FOR UPDATE SKIP LOCKED` only for queue claims; claim work and persist its lease in one short transaction.
- Use Redis locks only to reduce contention; never rely on them alone for consistency.

## Processing Records

- Use explicit processing states: `READY`, `PROCESSING`, `SUCCESS`, `FAILED`.
- Persist processing start time or lease expiration; claim work atomically.
- Set a terminal status on every completed or permanently failed path.
- Recover expired processing records through scheduled jobs; make retries and recovery idempotent.
- Validate replacement data before deleting existing records; perform replacement writes atomically.
- Allow partial batch success only when progress is persisted and retries are safe.
- Use a claim token or version to identify the current owner; reject completion from workers that lost the claim.

## Migrations (DB-06, DB-11, DB-18, DB-22, D-04)

- Prefer golang-migrate for new Go projects; reuse existing tooling. Use uniquely versioned files.
- Follow the repository's up/down policy (D-04 is open).
- Edit migrations introduced in an unmerged PR directly only if they have not been applied to any shared or official environment; never rewrite migrations already applied there or released to users. Add a new migration when compatibility requires it.
- Document purpose and synthetic examples for each changed table, column, and explicit index; include valid representative JSON data and key meanings for JSON columns (DB-23). Document column units and backfill requirements; keep schema qualification consistent.
- Align application validation limits with database column constraints.
- Never use ORM auto-migration against shared databases.
- Apply the full migration set to an empty database in CI, and the actual migration files in integration tests.
- Review locking and execution costs before migrating large tables.
- For incompatible changes use expand, backfill, contract (rollout order: chapter 10), with an idempotent `--dry-run` backfill job; record the rollout stage in the pull request.

For schema naming and design, see [chapter 5c](05c-schema-design.md). Use the project's version format and descriptive action names (DB-18). Test supported upgrades as well as fresh databases; document recovery and any irreversible data changes.

