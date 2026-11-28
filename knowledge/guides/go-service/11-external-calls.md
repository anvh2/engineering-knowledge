---
title: External services and side effects
description: gRPC client policies, idempotent remote writes, side effects kept outside transactions and transaction propagation.
group: integration
capabilities: api, external-integration
---
# 11. External Services and Side Effects

HTTP clients, downloads, archives and temporary files: chapter 11b.

## gRPC Clients (GO-15, D-15)

- Build connections with the project's connection factory (profile) once at startup; close them at shutdown; inject clients through constructors.
- Centralize timeout, retry, tracing, and metrics policies in client interceptors configured from application configuration.
- Define retry policies per RPC method or operation category; disable retries for unclassified and state-changing methods.
- Retry read-only operations only on documented transient failures, with bounded exponential backoff and jitter; never retry `NotFound`.
- Keep all attempts within the original deadline; preserve caller cancellation and shorter deadlines.
- Enable TLS certificate verification (SEC-06).
- Keep business idempotency and reconciliation in the service layer; never duplicate interceptor policies at call sites, and override defaults only when an operation requires it.
- Never assume a transport error proves that a remote operation was not executed.

### Read Operations

```go
resp, err := s.catalog.GetCourse(ctx, req)
if err != nil {
    logger.Error(err, "Catalog.GetCourse")
    return nil, err
}
```

### Write Operations

```go
req := &rewardpb.ApplyRewardRequest{
    RewardUserId:   rewardUserID,
    IdempotencyKey: usage.IdempotencyKey,
}

resp, err := s.rewards.ApplyReward(ctx, req)
if err != nil {
    logger.Error(err, "Rewards.ApplyReward")
    return nil, err
}
```

- The service that makes an external call logs its failure once there (GO-11); adapters in `internal/external/` return errors with context and do not log.
- Generate idempotency keys from stable business operation identifiers and persist them before executing the mutation.
- Reuse the same key across retries and reconciliation; never generate a new key for the same logical operation.
- Verify that the downstream service enforces idempotency.
- Classify mutation outcomes per chapter 6; reconcile ambiguous outcomes before creating independent attempts.

## External Side Effects (DB-10)

- Never execute external network calls or publish messages inside database transactions.
- Persist operation intent, protected by a uniqueness constraint, and commit it before executing the operation.
- Persist confirmed outcomes through explicit state transitions; keep pending state when the outcome is ambiguous.
- Reconcile unresolved operations through managed jobs (chapter 7b); make execution and outcome recording safe to retry.
- Use claim ownership and database constraints to prevent conflicting processing; use a transactional outbox for events.

```go
usage := &models.RewardUsage{
    AttemptID:      attemptID,
    RewardUserID:   rewardUserID,
    IdempotencyKey: idempotencyKey,
    Status:         models.UsagePending,
}

err := s.store.WithTransaction(ctx, func(tx store.Store) error {
    if err := tx.Attempts().Create(ctx, attempt); err != nil {
        return err
    }
    return tx.RewardUsages().Create(ctx, usage)
})
if err != nil {
    logger.Error(err, "Store.WithTransaction")
    return err
}

return s.applyReward(ctx, usage)
```

The operation must remain recoverable if the process terminates after committing the intent, sending the request, or receiving the response.

## Transaction Propagation

- Follow the transaction ownership rules in chapter 5b; pass transaction-scoped stores explicitly to participating methods.
- Use the supplied transaction store for every participating operation; never use the root store or open an independent transaction inside the flow.
- Helpers that run inside a transaction return errors to the transaction owner, which logs once (GO-11); keep them free of external side effects.

```go
func (s *Service) EndAttempt(ctx context.Context, tx store.Store, attemptID uint64) error {
    attempt, err := tx.Attempts().FindByIDForUpdate(ctx, attemptID)
    if err != nil {
        return err
    }
    if err := attempt.Transit(models.AttemptEnded); err != nil {
        return err
    }
    return tx.Attempts().UpdateStatus(ctx, attempt.ID, attempt.Status)
}
```
