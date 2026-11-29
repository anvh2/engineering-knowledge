---
title: "Go persistence: transaction implementation"
description: Go transaction-scoped stores, error handling and transaction implementation.
group: data
capabilities: data
---
# 5b. Go Persistence: Transaction Implementation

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

For lock ordering, processing leases and migrations, see [Database Transactions and Migrations](../database/transactions-migrations.md). Use project migration tooling (DB-22).
