---
title: Reconciliation and batch jobs
description: Scheduled reconciliation of external outcomes and resumable, bounded batch jobs and backfills.
group: data
capabilities: reconciliation, data-integrity
---
# 7b. Reconciliation and Batch Jobs

## Reconciliation (MSG-06)

- Persist `next_check_at` and `check_count` for reconcilable records.
- Claim due records atomically with row locks and processing leases (`FOR UPDATE SKIP LOCKED` when supported, DB-04), with a claim token or version.
- Execute provider queries outside database transactions (DB-10); reject updates from workers that no longer own the claim.
- Apply provider results through the same domain logic used by callbacks.
- Schedule subsequent checks with bounded intervals; stop at a confirmed terminal outcome or the configured deadline.
- Never treat deadline expiration alone as proof of external failure; preserve unresolved outcomes for investigation.
- Recover expired claims through scheduled jobs; make reconciliation safe to retry.
- Ship reconciliation jobs with the features that depend on them; document only commands the application implements (ARC-06).

## Batch Jobs and Backfills

```go
type BackfillParams struct {
    DryRun      bool
    BatchSize   int
    FromID      uint64
    ToID        uint64
    Concurrency int
}
```

```go
func (j *Jobs) Backfill(ctx context.Context, p BackfillParams) error {
    logger := log.WithTracingContextValues(j.log, ctx).WithName("Jobs.Backfill").WithValues("dry_run", p.DryRun)

    if err := p.Validate(); err != nil {
        return err
    }

    cursor := p.FromID

    for {
        if err := ctx.Err(); err != nil {
            return err
        }

        ids, err := j.store.NextIDs(ctx, cursor, p.ToID, p.BatchSize)
        if err != nil {
            return err
        }
        if len(ids) == 0 {
            return nil
        }

        g, gctx := errgroup.WithContext(ctx)
        g.SetLimit(p.Concurrency)

        for _, id := range ids {
            g.Go(func() error {
                return j.processOne(gctx, id, p.DryRun)
            })
        }

        if err := g.Wait(); err != nil {
            return err
        }

        cursor = ids[len(ids)-1]

        logger.Info("batch completed", "last_id", cursor, "batch_size", len(ids))
    }
}
```

- Expose jobs through dedicated CLI commands with these flags:
  - `--dry-run`: default `true` for data mutation jobs.
  - `--batch-size`: positive row limit, default `100`.
  - `--from-id`: exclusive lower bound.
  - `--to-id`: inclusive upper bound; `0` means unbounded.
  - `--concurrency`: default `1`.
- Validate parameters before processing; use ascending keyset pagination, not offsets.
- Bound concurrency with `errgroup.SetLimit`; propagate cancellation; handle `Wait` errors and stop on batch-level failures.
- Advance the resume cursor only after successful processing or durable recording of failed items; log the last completed cursor per batch.
- Allow item-level failures only when failed items remain independently retryable; make every item safe to repeat.
- Keep transaction boundaries at the item or bounded batch level; keep counters scoped to the run and concurrency-safe.
- Report processed, succeeded, failed, skipped, and planned counts; return failure when unresolved failures remain.
- Dry runs never mutate data, publish events, or trigger external side effects; log planned changes without sensitive data.
