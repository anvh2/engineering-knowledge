---
title: Concurrency
description: Context propagation, goroutine ownership, background workers, locks, business state in Redis and shared state.
group: development
capabilities: concurrency
---
# 8. Concurrency

## Context (GO-05)

- Accept `context.Context` as the first parameter of operations that perform I/O.
- Propagate the caller's context through handlers, services, stores, and external clients.
- Use the request context for requests, the consumer session context for messages, and the command context for jobs.
- Use `context.Background()` only at application roots and in tests; never replace an existing context with it.
- Never store request contexts in long-lived structs.
- Always release derived contexts through their cancellation functions.
- Use `context.WithoutCancel` only for operations that must complete independently of caller cancellation; bound them with a timeout and document why.

```go
defer func() {
    ctx, cancel := context.WithTimeout(context.WithoutCancel(ctx), lockReleaseTimeout)
    defer cancel()

    if err := lease.Release(ctx); err != nil {
        logger.Error(err, "lock release failed")
    }
}()
```

## Goroutines (GO-06)

```go
group, ctx := errgroup.WithContext(ctx)
group.SetLimit(s.cfg.Concurrency)

for _, id := range ids {
    group.Go(func() error {
        return s.processOne(ctx, id)
    })
}

if err := group.Wait(); err != nil {
    return err
}
```

- Define an owner, cancellation mechanism, and completion mechanism for every goroutine.
- Use `errgroup.WithContext` for concurrent operations that return errors, and `SetLimit` to bound them; use the derived context in every worker.
- Configure and validate worker limits through configuration or job parameters.
- Use `sync.WaitGroup` when error propagation is unnecessary; fixed worker pools only for continuous consumption.
- Handle and propagate errors returned by `Wait`; never drop worker errors silently.
- Never start a goroutine for an operation that is awaited immediately.
- Never start fire-and-forget goroutines on request paths; work that outlives the request goes to a managed job or consumer.
- Keep concurrency orchestration inside services, consumers, and jobs rather than handlers.

## Background Workers

- Derive worker contexts from the application lifecycle context; start loops through explicit lifecycle methods.
- Cancel and wait for all owned goroutines during shutdown; make shutdown idempotent and prevent duplicate starts.
- Make retry delays and channel operations interruptible through context cancellation; never use a bare `time.Sleep` in a retry loop.
- Stop tickers and release owned resources; never implement `Close` without stopping what the component owns.

## Locks (DB-09, D-14)

| Lock | Purpose |
| --- | --- |
| Database row lock | Protect transactional state changes. |
| Conditional database update | Enforce atomic state or version transitions. |
| Redis lease | Reduce contention across processes. |
| `sync.Mutex` | Protect shared in-process state. |

- Enforce business consistency through database constraints, row locks, or conditional updates; Redis locks only reduce contention.
- Follow consistent database lock ordering; define lock scopes and TTLs explicitly with validated configuration for tunable values and named constants for fixed limits (GO-25); centralize key formats.
- Treat lock contention as retryable, never as an invalid client request.
- Bound work under a lease with a timeout shorter than its TTL; revalidate database state before protected mutations.
- Use ownership tokens; never release a lock owned by another process.
- Release locks with a bounded, non-cancelled context, and handle release errors.

## Business State in Redis (D-16)

- Use Redis for caching, temporary coordination, and advisory locking; keep authoritative state in persistent storage.
- Never let Redis-only counters decide financial outcomes, rewards, entitlements, or critical transitions; derive them from persisted records or maintain them transactionally.
- Update derived cache values only after successful commits; make updates idempotent or invalidate keys.
- Define TTLs for temporary data; ensure eviction or failover cannot corrupt authoritative state; document acceptable loss.

## Shared State

- Prefer immutable data and request-scoped state.
- Protect shared mutable maps and structs with `sync.Mutex` or `sync.RWMutex`; use atomics for independent counters and flags, a mutex for multi-field invariants.
- Never copy structs containing mutexes or atomics after first use; use pointer receivers for them.
- Keep critical sections short; avoid network calls and slow I/O while holding in-process mutexes.
- Do not introduce mutable package-level state; run race detection for packages that use concurrency (TST-12).
