---
title: Go engineering standard
description: Go rules for formatting, errors, context, goroutines, logging, error translation, globals and outbound calls.
group: development
capabilities: backend, coding-standards
---
# Go engineering standard
Status: approved; owner approval D-01. Examples, exceptions and checks: knowledge/references/go/REFERENCE.md.

- GO-01 MUST format with gofmt and pass the repository lint configuration; SHOULD make that configuration runnable locally. [L1] (cal: mixed)
- GO-02 SHOULD use short lowercase package names and clear identifiers; avoid stutter and variables that shadow imported packages. [G2] (cal: mixed)
- GO-03 SHOULD define interfaces in the consuming package with only the methods it uses; return concrete types. Exception pending D-02: a shared transactional store. [L1, G4] (cal: mixed)
- GO-04 MUST check every returned error; wrap with `%w` and context when callers classify it; discard only documented best-effort cleanup; panic only for programmer errors or failed startup invariants. [L1, U1] (cal: mixed)
- GO-05 MUST pass `ctx` first and derive request and message work from the caller or consumer session, never `context.Background()`. Use `context.WithoutCancel` only for work that must outlive cancellation, commented. [L1] (cal: mixed)
- GO-06 MUST give every goroutine an owner, a stop signal and a way to wait for exit; `Close` stops and joins what `Start` launched. No fire-and-forget goroutines on request paths (use a managed job or consumer), and none for a call awaited immediately. [U1, L1; Local approved policy D-29] (cal: gap)
- GO-07 SHOULD not expose mutable internal slices or maps without an ownership contract. [U1]
- GO-08 SHOULD keep the normal path readable, returning early on failure. [L1] (cal: established)
- GO-09 SHOULD use consistent receiver names and types; never copy synchronization primitives. [G2]
- GO-10 MUST use the pinned toolchain and run build, vet, `-race` tests and configured lint (TST-11, TST-12). [Local approved policy D-30]
- GO-11 MUST log each error once, where it originates (a store, external or parsing call made here) or is translated; callers return or map it without logging. A degraded path logs where it handles the error. [U1, G4; Local approved policy D-09] (cal: mixed)
- GO-12 SHOULD avoid mutable package-level state; inject config, loggers and clients. Only `main` exits, once, via a `run() error`. [U1, G4] (cal: mixed)
- GO-13 MUST translate errors at the owning business/application boundary: known failures to catalog errors, others to the generic internal error after logging (GO-11). Handlers pass errors through; the applicable transport or desktop boundary maps errors to the public contract and handles panic recovery where supported. [Local approved policy D-19] (cal: established)
- GO-14 SHOULD treat over about six constructor dependencies, or a file over about 1000 lines, as a prompt to split, not a hard limit (D-05). [Local preference; D-01] (cal: gap)
- GO-15 MUST give every outbound call a deadline from configuration; transport retries apply only to idempotent calls on transient codes (unavailable, overloaded), with capped backoff and jitter. [A1, A2] (cal: gap)
- GO-16 MUST keep objects shared across requests (services, handlers) free of per-request mutable state; per-call state lives in a value created per call; synchronize shared mutable state. [Local approved policy D-01] (cal: gap)
- GO-17 SHOULD group related variable declarations in one `var ( ... )` block. [Local approved policy D-29]
- GO-18 SHOULD handle errors with flat `if` checks, special errors first (`if errors.Is(err, X)`), then `if err != nil`; never `switch` to pick handling, log messages or levels. [Local approved policy D-29]
- GO-19 MUST format struct literals with one field per line, except simple literals of up to four fields with short names and values that remain readable inline; align with gofmt. [Local approved policy D-37]
- GO-20 SHOULD initialize complex struct literals in meaningfully named local variables before passing them to functions; simple inline literals allowed by GO-19 may be passed directly. [Local approved policy D-37]
- GO-21 MUST define the client-facing error catalog in `pkg/erp` (erp: error repository); retain the existing catalog package only with an approved scoped exception (GEN-06). [Local approved policy D-41]

- GO-22 SHOULD scope error-only calls in `if err := f(); err != nil` when the error is not needed afterward. [Local approved policy D-52]
- GO-23 SHOULD use descriptive names and concise comments explaining non-obvious constraints; document complex contracts as fully as needed. [Local approved policy D-53]
- GO-24 SHOULD pass nil to an error logger for a genuine anomaly without a Go error when the logger supports it; do not manufacture errors solely for logging. [Local approved policy D-46]
- GO-25 SHOULD put operationally tunable durations and limits in validated configuration with defaults; fixed protocol and schema limits remain constants. [Local approved policy D-51]
