# 8. Concurrency

## Context (Keep, GO-05)
- `ctx` is the first parameter of anything that does I/O.
- Request work uses the request context. Message work uses the consumer session's context. Jobs use the context created in the command.
- `context.Background()` belongs in `main`, tests and job roots only. Each of the roughly 70 production uses in one service today needs a reason or a fix.
- Use `context.WithoutCancel(ctx)` only for work that must finish after the caller goes away, with a comment. Examples: recording the outcome of a provider call that was already sent; releasing a lock in a deferred call.

## Goroutines (Adopt, GO-06)
Before writing `go`, answer three questions: who owns it, what stops it, and who waits for it.
- **Fan-out with a result**: `errgroup.WithContext` with `SetLimit(n)`. The first error cancels the rest.
- **Worker pool over a list**: the same errgroup, or a fixed pool reading a closed channel with a `sync.WaitGroup`. Size the pool from config, not a literal 20.
- **Long-running loop**: `Start` derives a cancellable context and starts the loop; `Close` cancels and waits on a `done` channel.
- **Avoid**: a goroutine that makes one RPC and sends the result on an unbuffered channel the caller reads at once. Call the function directly.
- **Avoid**: worker pools inside handlers. Move them to a service, or to an async job if the work outlives the request.

## Locks (Keep, with limits; DB-09; D-14)
Three kinds of lock are in use:

| Lock | Used for | Safe because |
| --- | --- | --- |
| Row lock (`SELECT ... FOR UPDATE`) in a transaction | state transitions (orders, transactions, aggregate rows) | the database releases it at commit; correctness lives here |
| Redis lease (`TryLease`, no wait) | "only one refresh of this scope at a time"; busy means redeliver | the write is re-checked under the row lock |
| Redis per-user mutex with a TTL (`Obtain`, about 5 minutes) | serializing one user's start, submit and end calls | **only while the call finishes inside the TTL**; nothing re-checks it at the database |

Rules:
- Correctness relies on the database: a row lock or a conditional update. A Redis lock alone is advisory.
- Release locks with `context.WithoutCancel(ctx)` in the defer. A cancelled request context must not leave a lock until its TTL expires.
- A lock that cannot be obtained is a retryable outcome (`ErrBusy`, or "retry shortly"). It is not a bad request.
- Bound work under a lease with `context.WithTimeout` shorter than the lease TTL, as the aggregate builder does.
- Keep lock scopes and TTLs as named constants next to the code that takes them.

## Business state in Redis (Decide D-16)
Redis is a cache and a lock service. When a counter in Redis changes what the user is awarded (answer streaks that grant bonus points), then:
- an eviction, flush or failover silently changes results;
- an increment made before the database commit is not rolled back when the commit fails, so a retried submission counts twice.

Interim default: increment such counters only after the database commit, give them a TTL, and document that loss is acceptable. If loss is not acceptable, derive the value from the persisted answers instead.

## Shared state (Keep)
- Protect maps and counters shared by goroutines with a mutex, or use `atomic` types. Run `go test -race` on every package that starts goroutines.
- Never copy a struct that contains a `sync.Mutex`. Pass pointers.

## Checklist
- [ ] Every `go` has an owner, a stop signal and a wait.
- [ ] No `context.Background()` in request or message paths.
- [ ] Every lock has a named scope and TTL, is released with a non-cancelled context, and is backed by a database check where correctness matters.
