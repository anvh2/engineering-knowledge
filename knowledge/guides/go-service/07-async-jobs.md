# 7. Messaging, callbacks and jobs

## Publishing events (Keep, MSG-02)
State changes are published from the database, not by a second write to the broker:
- An `events` table (append-only, with a unique `dedup_key`) is written in the same transaction as the state change.
- Change data capture (a binlog connector) relays inserts to Kafka. Consumers read the CDC envelope and act only on creates and snapshots.
- An event's JSON shape is a contract: messages already queued must still decode after you deploy. Add fields; never rename or retype them.

## Consumers (Keep the intent, fix the plumbing)
Two acceptable designs, both idempotent (MSG-03):
- **Trigger** (Keep): the event says "something about profile P in course C changed". The handler recomputes the affected rows from source tables. Duplicate, late or out-of-order events converge on the same result. Prefer this for aggregates.
- **Deduplicated apply**: the handler applies the event once, guarded by a unique key; a duplicate-key error is success.

Plumbing rules (Adopt; several are broken today):
```go
func (h *groupHandler) ConsumeClaim(sess sarama.ConsumerGroupSession, claim sarama.ConsumerGroupClaim) error {
    for msg := range claim.Messages() {
        ctx := sess.Context() // not context.Background(): cancels on rebalance and shutdown
        env, err := h.decode(msg.Value)
        if err != nil {
            h.deadLetter(ctx, msg, err) // record it where an operator will see it; never only log
            sess.MarkMessage(msg, "")
            continue
        }
        switch err := h.handle(ctx, env); {
        case err == nil, errors.Is(err, ErrPermanent):
            sess.MarkMessage(msg, "")
        default:
            if !h.retry.Wait(ctx, msg) { // bounded exponential backoff with jitter; false = give up
                h.deadLetter(ctx, msg, err)
                sess.MarkMessage(msg, "")
            }
        }
    }
    return nil
}
```
- Build the schema-registry client and other clients once per consumer, not per message (MSG-07).
- `Start` launches the loop; `Close` cancels it and **waits** for it (chapter 8). **Avoid** `Close` that returns nil without stopping anything, and retry loops that `time.Sleep` without watching `ctx`.
- Classify handler errors as **permanent** (malformed, unknown record, no longer applicable: ack and record) or **transient** (lock busy, dependency down: retry). A busy aggregate lease is transient: return an error so the message is redelivered, never drop it.

## Third-party callbacks (Keep, SEC-07, SEC-08)
The payment flow is the reference implementation:
1. A raw HTTP route outside the gateway middlewares, with the body bounded (`http.MaxBytesReader`).
2. Parse known fields, truncated to their documented lengths. Secrets and personal fields are tagged `json:"-"`.
3. Find the local transaction by **our** reference. A reference with a foreign prefix is ignored with a success acknowledgement.
4. Verify the signature with a constant-time compare.
5. Store the notification as an immutable event, then acknowledge. The acknowledgement is one of OK, Ignore, Reject or Retry; only a failed write returns Retry.
6. Apply asynchronously through CDC. A verified notification is applied as is. An unverified one only triggers a provider query, whose answer is applied.
7. Before applying, the result must match the stored account, reference, amount and currency. A mismatch is recorded as rejected and never applied.
8. A browser return is navigation only. Redirect to the URL stored on the order, which was allow-listed by scheme and host when the order was created.

## Reconciliation (Keep, MSG-06)
- Each transaction has `next_check_at` and `check_count`. A settle job claims due rows (`SKIP LOCKED` plus a lease), queries the provider, and applies the answer through the same function callbacks use.
- It stops when the answer is final or a deadline passes (session end + grace + late window).
- A process that does not finish its work must still leave the row due. Whatever was not recorded is retried.
- **Avoid** documenting a reconciliation command that the binary does not have. Ship the job with the feature, or say in the README that it is not built yet (ARC-06).

## Batch jobs and backfills (Keep)
The backfill jobs are the model for every job:
```go
type BackfillParams struct {
    DryRun      bool  // default true from the CLI
    BatchSize   int   // default 100
    FromID      int64 // exclusive; resume point printed after each batch
    ToID        int64 // inclusive; 0 = no upper bound
    Concurrency int   // default 1
}

func (j *Jobs) Backfill(ctx context.Context, p BackfillParams) error {
    cursor := p.FromID
    for {
        if err := ctx.Err(); err != nil {
            return err
        }
        ids, err := j.store.NextIDs(ctx, cursor, p.ToID, p.BatchSize) // WHERE id > ? ORDER BY id LIMIT ?
        if err != nil {
            return fmt.Errorf("list ids after %d: %w", cursor, err) // stop: resumable from cursor
        }
        if len(ids) == 0 {
            return nil
        }
        g, gctx := errgroup.WithContext(ctx)
        g.SetLimit(p.Concurrency)
        for _, id := range ids {
            g.Go(func() error {
                j.processOne(gctx, id, p.DryRun) // per-item failures are counted and logged, not returned
                return nil
            })
        }
        _ = g.Wait()
        cursor = ids[len(ids)-1]
        j.log.Info("batch done", "last_id", cursor, "stats", j.stats.Snapshot())
    }
}
```
- Page by ascending key, never by offset, so the job terminates and resumes.
- A batch-level failure (the dependency is down) stops the job. An item-level failure is counted and the job continues.
- Dry run computes everything and writes nothing. Log what would change.
- Counters live on the job instance, not in a package-level variable.
- The work per item must be idempotent: running a batch twice produces the same rows.

## Checklist
- [ ] Every consumer states its ack point, its poison-message path, its idempotency mechanism and its shutdown behaviour.
- [ ] Callbacks persist before acknowledging and verify before applying.
- [ ] Jobs have dry run, keyset paging, a resume cursor and idempotent items.
