---
title: Messaging and callbacks
description: Transactional outbox publishing, idempotent consumers with retries and dead letters, and third-party callbacks.
group: integration
capabilities: async-jobs, messaging
---
# 7. Messaging and Callbacks

Reconciliation and batch jobs: chapter 7b. Broker and CDC stack: project profile.

## Event Publishing (MSG-02)

- Use a transactional outbox: an append-only `events` table with a unique `dedup_key`, written in the same transaction as the business state.
- Relay committed events through CDC; never make independent database and broker writes for one state change.
- Publish immutable payloads with stable event identifiers and enough aggregate identifiers.
- Add backward-compatible fields only; never rename, remove, or retype fields without versioning.
- Handle duplicate delivery and CDC snapshot replay.

## Consumers (MSG-03 to MSG-05, MSG-07, MSG-08)

Use one of the following idempotency patterns:

- **Trigger:** Recompute affected data from authoritative source tables. Prefer this for derived aggregates.
- **Deduplicated apply:** Apply the event and persist its deduplication key in the same transaction.

```go
func (h *groupHandler) ConsumeClaim(sess sarama.ConsumerGroupSession, claim sarama.ConsumerGroupClaim) error {
    ctx := sess.Context()

    for msg := range claim.Messages() {
        if err := ctx.Err(); err != nil {
            return err
        }

        if err := h.processMessage(ctx, msg); err != nil {
            return err
        }

        sess.MarkMessage(msg, "")
    }

    return nil
}
```

- Use the shared consumer implementation (MSG-08); do not copy consumer loops into a service. Fix lifecycle and retry defects there.
- Use the consumer session context for all message processing; build schema registry and dependency clients once per consumer.
- Process messages sequentially within each partition unless ordering and offset safety are explicitly guaranteed.
- Decode and validate envelopes; handle create and snapshot operations for append-only event tables.
- Acknowledge only after successful processing or durable failure recording; never advance offsets past unresolved messages.
- Make duplicate processing safe through constraints or deterministic recomputation; a duplicate deduplication key is success.
- Classify failures (MSG-04): lock contention and temporary dependency failures are transient; retry the current message with bounded, interruptible exponential backoff and jitter before later ones.
- Persist permanent failures and exhausted retries to a dead-letter destination before acknowledging; do not acknowledge if that write fails. A poison message must not loop forever.
- Do not treat shutdown or rebalance cancellation as a permanent failure.
- `Start` launches tracked work; `Close` cancels intake and waits for in-flight handlers (MSG-05, GO-06). A `Close` that returns without stopping anything is a defect.

## Third-Party Callbacks (SEC-07, SEC-08, MSG-01)

- Register dedicated HTTP routes for provider callbacks, keeping recovery, tracing, and security middleware.
- Bound request bodies with `http.MaxBytesReader`; parse only documented fields and validate their lengths.
- Preserve the original signed payload; verify signatures with constant-time comparison or the provider's mechanism.
- Resolve local transactions by internally generated references; ignore foreign references per the provider's acknowledgement contract.
- Never trust callback-provided identifiers, amounts, or states: validate provider account, reference, amount, and currency against stored values; record mismatches as rejected without changing business state.
- Persist notifications as immutable, deduplicated events before acknowledging; return a retryable acknowledgement when persistence fails.
- Apply persisted notifications asynchronously, through the same domain transition logic used by reconciliation.
- Use unverified notifications only as reconciliation triggers; never apply unverified data directly.
- Treat browser returns as navigation only, never as proof of payment; redirect only to stored URLs validated against allowed schemes and hosts.
