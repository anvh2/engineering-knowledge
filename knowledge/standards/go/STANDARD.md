# Go engineering standard
Status: draft; industry baseline calibrated against two production Go services (2026-11-28); owner approval pending. Calibration markers: see ENGINEERING.md. Examples, exceptions and checks: knowledge/references/go/REFERENCE.md.

- GO-01 MUST format with gofmt and pass the repository lint configuration; SHOULD make that configuration runnable locally. [L1] (cal: mixed)
- GO-02 SHOULD use short lowercase package names and clear identifiers; avoid package-name stutter and local variables that shadow imported packages. [G2] (cal: mixed)
- GO-03 SHOULD define interfaces in the consuming package with only the methods it uses; return concrete types. Exception pending owner decision D-02: a shared transactional store boundary. [L1, G4] (cal: mixed)
- GO-04 MUST check every returned error; wrap with `%w` and context when callers classify it. Discard only documented best-effort cleanup. Panic only for programmer errors or failed startup invariants. [L1, U1] (cal: mixed)
- GO-05 MUST pass `ctx` first and derive request or message work from the caller, server or consumer session, never `context.Background()`. Use `context.WithoutCancel` only for work that must outlive cancellation, with a comment. [L1] (cal: mixed)
- GO-06 MUST give every goroutine an owner, a stop signal and a way to wait for exit; `Close` stops and joins what `Start` launched. Do not spawn a goroutine for a call that is awaited immediately. [U1, L1] (cal: gap)
- GO-07 SHOULD avoid exposing mutable internal slices/maps without an explicit ownership contract. [U1]
- GO-08 SHOULD keep the normal path readable, returning early on failure. [L1] (cal: established)
- GO-09 SHOULD use consistent receiver names and types; never copy synchronization primitives. [G2]
- GO-10 MUST use the pinned toolchain and run build, vet, tests and configured lint; run `-race` for concurrent code. [Local proposed policy]
- GO-11 MUST handle each error once: return it wrapped, or log it and degrade, not both. Unexpected errors are logged once at the boundary. [U1, G4] (cal: gap)
- GO-12 SHOULD avoid mutable package-level state; inject config, loggers and clients. Only `main` exits, once, via a `run() error`. [U1, G4] (cal: mixed)
- GO-13 MUST translate errors at the public API boundary in one place: known domain errors to stable codes, all others to a generic internal error without internal text. Recover panics in the outermost interceptor. [Local proposed policy] (cal: established)
- GO-14 SHOULD treat more than about six constructor dependencies, or a file over about 1000 lines, as a prompt to split responsibilities, not a hard limit; owner decision D-05. [Local preference] (cal: gap)
- GO-15 MUST give every outbound call a deadline from configuration; transport retries apply only to idempotent calls on transient codes (unavailable, overloaded), with capped backoff and jitter. [A1, A2] (cal: gap)
- GO-16 MUST keep objects shared across requests (services, processors, handlers) free of per-request mutable state; per-call state lives in a value created for that call, and shared mutable state is synchronized. [Local proposed policy] (cal: gap)

Prefer a consumer-specific dependency to a generic service interface:
```go
type itemFinder interface {
    Find(ctx context.Context, id string) (Item, error)
}
```
Do not mirror every method of a concrete type in an interface. Exceptions: externally defined contracts and genuinely shared abstractions.
