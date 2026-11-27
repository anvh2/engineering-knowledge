# Go engineering standard
Status: draft industry baseline; owner calibration pending.

- GO-01 MUST format Go changes with gofmt; use the repository's import and lint configuration. [L1]
- GO-02 SHOULD choose short lowercase package names and clear identifiers; avoid redundant package-name prefixes. [G2]
- GO-03 SHOULD introduce interfaces at the consuming boundary when substitution is useful; return concrete types where appropriate. [L1]
- GO-04 MUST handle meaningful errors; preserve error identity when callers need classification. Avoid panic for ordinary failures. [U1]
- GO-05 SHOULD pass context explicitly as the first parameter for cancellable operations; never pass nil context. [L1]
- GO-06 MUST define ownership and termination of spawned goroutines; synchronize shared mutation. [U1]
- GO-07 SHOULD avoid exposing mutable internal slices/maps without an explicit ownership contract. [U1]
- GO-08 SHOULD keep the normal execution path readable, returning early on failures. [L1]
- GO-09 SHOULD use consistent receiver names and receiver types; avoid copying synchronization primitives. [G2]
- GO-10 MUST use the repository-pinned toolchain and verify tests, vet and configured lint; run race checks for concurrent changes when supported. [Local proposed policy]

## Original example
Prefer a consumer-specific dependency to a large generic service interface:
```go
type itemFinder interface {
    Find(ctx context.Context, id string) (Item, error)
}
``
Avoid creating an interface merely to mirror every method on a concrete implementation. Exceptions: externally defined contracts and genuinely shared abstractions.
