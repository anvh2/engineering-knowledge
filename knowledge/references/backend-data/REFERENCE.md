---
title: Backend data and messaging reference
description: Examples for locked state transitions, queue claims, idempotency, consumer failures, callbacks and distributed locks.
group: persistence
capabilities: persistence
---
# Backend data and messaging reference
Load on demand when designing or reviewing persistence, state machines, consumers or third-party callbacks. Rules: standards/database, standards/messaging, standards/security (SEC-05 to SEC-08). Examples are original and synthetic.

## Calibration summary (2026-11-28)
Strong practices observed and adopted:
- State machines as transition tables in the domain model; writers lock the parent row, then its children, and validate the transition under the lock (DB-03, ARC-07).
- State, history event and outbox row committed in one transaction; change data capture relays events to a consumer (DB-02, MSG-02).
- Inbound provider notifications stored as immutable events before the HTTP acknowledgement, with explicit outcomes: accepted, ignored, rejected, retry (MSG-01).
- Unverified notifications used only as triggers to query the provider; amount, currency, account and reference checked before applying; mismatches recorded as rejected (SEC-07).
- Aggregates rebuilt from source data on every event, so duplicate, late and out-of-order events converge (MSG-03).
- Due work claimed with `FOR UPDATE SKIP LOCKED` plus a lease column (DB-04); reconciliation until a final answer or deadline (MSG-06).
Defects observed and turned into rules: decode failures marked consumed with only a log line; a handler error that loops a poison message; per-message background context; a schema-registry client built per message; tests that auto-migrate a database outside the migration files; credentials and disabled TLS verification in committed config.

## State transition under lock (DB-02, DB-03, ARC-07)
```go
var next = map[Status][]Status{
    Pending:  {Active, Canceled},
    Active:   {Done, Failed},
    Failed:   {Done}, // late success is still accepted
}

func (o *Order) Transit(to Status) error {
    if !slices.Contains(next[o.Status], to) {
        return fmt.Errorf("order %d: %s -> %s not allowed", o.ID, o.Status, to)
    }
    o.Status = to
    return nil
}

err := store.InTx(ctx, func(tx Store) error {
    o, err := tx.LockOrder(ctx, id) // SELECT ... FOR UPDATE, then its children by id
    if err != nil {
        return err
    }
    if err := o.Transit(Done); err != nil {
        return err
    }
    if err := tx.UpdateOrder(ctx, o); err != nil {
        return err
    }
    return tx.AppendEvent(ctx, Event{OrderID: o.ID, Type: "order.done", Key: dedupKey})
})
```
Test (TST-07): a table of every (from, to) pair asserting allowed or rejected, plus a test that two concurrent transitions leave exactly one event.

Exception: read-only paths may read without locks when the fields they need are immutable once set; state that in a comment.

## Queue claims with SKIP LOCKED (DB-04)
```sql
SELECT id FROM jobs WHERE due_at <= ? ORDER BY due_at LIMIT ? FOR UPDATE SKIP LOCKED;
UPDATE jobs SET due_at = ? /* now + lease */ WHERE id IN (...);
```
Commit the claim before doing slow external work; the lease makes rows reappear if the worker dies. Never use `SKIP LOCKED` to read data that must be consistent.

## Idempotency (DB-05, MSG-03)
- Caller-supplied business reference (for example `(source, ref)`) with a unique index. A repeat returns the existing record; a repeat with a different amount or owner is a conflict.
- Event deduplication key (for example `provider:ref:result`) with a unique index; a duplicate insert is success for the receiver.
- Trigger-style consumers recompute the affected rows from source tables instead of applying the event payload as a delta.

## Consumer failure handling (MSG-04, MSG-05, MSG-07)
| Failure | Action |
| --- | --- |
| Malformed or undecodable payload | Ack, record to a dead-letter topic or rejected-event table, alert on its rate |
| Refers to a record that no longer applies | Ack, log at info with identifiers |
| Lock busy, dependency down, timeout | Do not ack; retry with capped exponential backoff and jitter |
| Repeated transient failure past a limit | Move to dead letter with the last error; alert |

Use the consumer session's context per message. Build registry and RPC clients once. On shutdown, stop fetching, let in-flight handlers finish within a deadline, then commit offsets.

## Third-party callbacks (SEC-07, SEC-08, MSG-01)
1. Bound the request body and parse only known fields; tag secrets and personal fields so they are never serialized (`json:"-"`).
2. Verify the signature with `crypto/subtle.ConstantTimeCompare`.
3. Locate the local record by our own reference; reject foreign references.
4. Persist the notification as an event, then acknowledge. Ack retry (non-2xx) only when persistence failed.
5. If the signature is invalid or missing, do not apply the claimed status; schedule a provider query.
6. A browser return is navigation only. Redirect to the URL stored on the record, never a request parameter.

## Distributed locks (DB-09)
A Redis lease that expires can be held by two workers at once. Keep the cache lock to reduce contention, and make the database decide: lock the row with `FOR UPDATE`, or update with a version or lease token in the `WHERE` clause and treat zero affected rows as lost ownership.

## Schema and pools (DB-06, DB-07)
- Migrations are numbered files applied by the deployment tool; tests create schema from the same files. Code-first auto-migration is acceptable only for throwaway local databases.
- Pool limits come from config: max open below the database's per-client budget, idle at or below open, lifetime shorter than the server or proxy idle timeout.

## Secrets and insecure flags (SEC-05, SEC-06)
- Tracked config files contain only placeholders or empty values; real values come from environment or a secret store at runtime. Sandbox credentials are still credentials.
- Once a secret is committed, rotate it; deleting it from the latest commit is not enough.
- Pattern worth copying: `Validate()` refuses `skip_*_verify: true` unless the environment is local development, so an insecure flag cannot reach production by accident.
