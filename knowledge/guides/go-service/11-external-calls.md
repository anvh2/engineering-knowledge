# 11. Calling other services and handling files

## The shared gRPC client: know its defaults (Decide D-15)
Every downstream client is built by the kit's `NewConnection(cfg)`. As vendored at the calibration revision, it:
- retries up to 3 times with a fixed 100 ms linear backoff and no jitter;
- retries on `NotFound`, `Aborted`, `Internal` and `ResourceExhausted`, but **not** on `Unavailable`;
- sets no default deadline, so a call waits as long as the caller's context allows;
- disables certificate verification whenever TLS is turned on;
- applies the same policy to every method, reads and writes alike.

Consequences:
- A write that fails with `Internal` *after* the server applied it is sent again. Without an idempotency key, the effect happens twice: a reward consumed twice, an event published twice.
- Retrying `NotFound` adds latency and fixes nothing.
- The one code that means "not sent, safe to retry" (`Unavailable`) is not retried.

Until D-15 changes the kit, do this in services (**Adopt**):
```go
// reads: bounded and retried on transient codes only
ctx, cancel := context.WithTimeout(ctx, s.cfg.Downstream.ReadTimeout) // e.g. 2s, from config
defer cancel()
resp, err := s.catalog.GetCourse(ctx, req,
    grpc_retry.WithCodes(codes.Unavailable, codes.ResourceExhausted),
    grpc_retry.WithBackoff(grpc_retry.BackoffExponentialWithJitter(100*time.Millisecond, 0.2)))

// writes: bounded, never retried by the transport; the caller decides
ctx, cancel = context.WithTimeout(ctx, s.cfg.Downstream.WriteTimeout)
defer cancel()
_, err = s.rewards.ApplyReward(ctx, &rewardpb.ApplyRewardRequest{
    RewardUserId:   id,
    IdempotencyKey: fmt.Sprintf("attempt:%d:reward:%d", attemptID, id), // needs server support
}, grpc_retry.Disable())
```
If the downstream API has no idempotency key, treat every write error as **ambiguous** (chapter 6) and reconcile; never retry blindly.

## Never call out from inside a database transaction (Adopt, DB-10)
**Avoid**: today, reward consumption calls the reward service inside `WithTransaction`.
```go
err := s.store.WithTransaction(ctx, func(tx store.Store) error {
    if err := tx.RewardUsages().Create(ctx, usage); err != nil {
        return err
    }
    _, err := s.rewards.ApplyReward(ctx, req) // remote side effect inside the tx
    return err                                // commit may still fail after the remote applied
})
```
This breaks in both directions:
- The remote call succeeds and the commit fails: the turn is consumed and there is no local record.
- The remote call fails after applying: the local row rolls back and the remote change stays.

The transaction also holds a connection and row locks for the duration of a network call.

**Do**: record intent, call outside the transaction, record the outcome, reconcile the gap.
```go
// 1. intent, in the business transaction
usage := &model.RewardUsage{AttemptID: attemptID, RewardUserID: id, Status: model.UsagePending}
err := s.store.WithTransaction(ctx, func(tx store.Store) error {
    if err := tx.Attempts().Create(ctx, attempt); err != nil {
        return err
    }
    return tx.RewardUsages().Create(ctx, usage) // unique (attempt_id, reward_user_id)
})
// 2. side effect, outside, with an idempotency key derived from the usage
_, callErr := s.rewards.ApplyReward(ctx, applyRequest(usage))
// 3. outcome
switch {
case callErr == nil:
    s.markUsage(ctx, usage, model.UsageApplied)
case isRejected(callErr):
    s.markUsage(ctx, usage, model.UsageFailed)
default:
    // ambiguous: leave PENDING; the reconciliation job asks the reward service
}
```
The same applies to publishing messages: write an outbox row in the transaction and let CDC publish it (chapter 7).

## Nested transactions by accident (Avoid)
A function that receives a transaction store must pass `tx` down. It must not call a service method that opens its own transaction on `s.store`. Today, a reward helper called inside an attempt transaction opens a second, independent transaction:
- the request holds two pool connections at once;
- the two writes commit separately, so they are not atomic.

**Keep** the pattern the attempt service uses for `End(ctx, st store.Store, ...)`: methods that take part in a caller's transaction accept the store as a parameter.

## HTTP clients and downloads (Adopt, SEC-09)
**Avoid** `http.Get(url)`. It uses the default client, which has no timeout. **Keep** the payment provider client as the model: a timeout from config, `http.NewRequestWithContext`, and the response read through `io.LimitReader` with a 1 MB cap. Use one client per purpose with explicit limits:
```go
var downloadClient = &http.Client{Timeout: 2 * time.Minute}

func download(ctx context.Context, url string, maxBytes int64, dst io.Writer) error {
    req, err := http.NewRequestWithContext(ctx, http.MethodGet, url, nil)
    if err != nil {
        return err
    }
    resp, err := downloadClient.Do(req)
    if err != nil {
        return fmt.Errorf("download: %w", err)
    }
    defer resp.Body.Close()
    if resp.StatusCode != http.StatusOK {
        return fmt.Errorf("download: status %s", resp.Status)
    }
    n, err := io.Copy(dst, io.LimitReader(resp.Body, maxBytes+1))
    if err != nil {
        return fmt.Errorf("download: %w", err)
    }
    if n > maxBytes {
        return fmt.Errorf("download: larger than %d bytes", maxBytes)
    }
    return nil
}
```
Archives are untrusted input even when they come from our own storage, because a user uploaded them:
- **Keep** the zip-slip check: the joined path must stay under the destination directory.
- **Adopt** limits on entry count, per-entry size and total uncompressed size, checked while copying with `io.LimitReader`, not by trusting the header.
- **Adopt** cleanup of the directory you created. If the helper returns a subdirectory, the caller must still remove the parent temporary directory. One helper today returns the single root folder, so the `unzip_*` parent is left behind on every import.
- Write files with fixed permissions (`0o644`, `0o755`), not the mode stored in the archive.

## Checklist
- [ ] Every outbound call has a deadline from config.
- [ ] Reads retry only on `Unavailable` and `ResourceExhausted`, with jitter. Writes are not retried by the transport.
- [ ] Every remote write carries an idempotency key, or its errors are treated as ambiguous and reconciled.
- [ ] No remote call or publish inside a database transaction.
- [ ] Downloads and archives are bounded and cleaned up.
