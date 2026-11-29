---
title: Go reference
description: Examples, exceptions and checks for the Go standard, covering interfaces, errors, context, goroutines and globals.
group: development
capabilities: backend, go-service
---
# Go reference: examples, exceptions and checks
Load on demand when writing or reviewing Go. Rules live in standards/go/STANDARD.md. Examples are original and synthetic; they do not come from any reviewed repository.

## Calibration summary (2026-11-28)
Two production services were reviewed: a transactional gateway (about 60 files, no tests) and a content and aggregation service (about 330 files, 41 test files). Both build and pass `go vet`. Findings that shaped the rules:
- Established: early returns; error wrapping with `%w`; sentinel errors for classification; one error-translation interceptor with panic recovery outermost (GO-13); documented invariants in doc comments.
- Mixed: interface placement (one service exposes every service as a producer-side interface, the other uses concrete types plus small unexported consumer interfaces); package-level `cfg` and `logger` globals; gofmt drift in one file; unchecked errors from spreadsheet setters.
- Gap: log-and-return at several layers (GO-11); consumer goroutines started in `Start` and never joined in `Close` (GO-06); per-message `context.Background()` (GO-05); constructors with up to 13 positional dependencies and files over 2000 lines (GO-14).

## GO-03 interfaces
Do:
```go
// package billing (consumer)
type ledger interface {
    Append(ctx context.Context, e Entry) error
}

func NewSettler(l ledger) *Settler { return &Settler{ledger: l} }
```
Avoid: a producer package exporting `type Service interface { ...all 12 methods... }` with one implementation and returning it from `NewService`. It hides concrete methods and forces `nolint` suppressions for linters such as `ireturn`.

Exception candidate (D-02): a persistence boundary such as `Store` with `WithTransaction(ctx, func(Store) error) error`, used by many services and replaced by a transactional fake in tests, may be declared beside its implementation. Keep it composed of small per-aggregate interfaces.

Check: `grep -rn "^type .* interface" internal/` and confirm each interface has more than one implementation or a consumer that substitutes it in tests.

## GO-04, GO-11 and GO-13 errors (D-09, D-19)
Do: log once where the error originates (the store, external or parsing call this function made) or where you translate it; callers return or map it without logging.
```go
func (s *Settler) Settle(ctx context.Context, id string) error {
    logger := log.WithTracingContextValues(s.log, ctx).WithName("Settler.Settle")

    inv, err := s.repo.Invoice(ctx, id)
    if errors.Is(err, store.ErrNotFound) {
        return ErrInvoiceNotFound
    }
    if err != nil {
        logger.Error(err, "Repo.Invoice")
        return ErrInternal
    }
    ...
}

// at the RPC boundary: map catalog errors to transport codes
func ErrorInterceptor(log logr.Logger) grpc.UnaryServerInterceptor {
    return func(ctx context.Context, req any, info *grpc.UnaryServerInfo, h grpc.UnaryHandler) (any, error) {
        resp, err := h(ctx, req)
        if err == nil {
            return resp, nil
        }
        var pub *PublicError
        if errors.As(err, &pub) {
            return nil, pub
        }
        // Reached only when a service returned an untranslated error (GO-13); the service did not log it.
        log.Error(err, "unhandled error", "method", info.FullMethod)
        return nil, ErrInternal
    }
}
```
Avoid: logging the same failure in the store, the service and the handler; logging an error a callee already logged; wrapping the same error twice with an identical prefix; passing a nil error to `logger.Error`; choosing log messages or levels with `switch` (GO-18).

Exception: a background loop with no caller logs and continues; that is handling the error once.

Check: errcheck clean (`golangci-lint run` with errcheck enabled); for each `logger.Error`, confirm the error came from a call made in that function and that no caller logs it again.

## GO-05 context
- Derive from the request, the server, or the consumer session (`session.Context()` for a Kafka consumer group handler).
- `context.WithoutCancel(ctx)` is right for recording an outcome after an external call whose result must be reconciled, or for releasing a lock during shutdown. Comment why.
- `context.Background()` is acceptable in `main`, in tests, and in one-off jobs whose root context is created there.

Check: `grep -rn "context.Background()" --include=*.go . | grep -v _test.go` and justify each remaining hit.

## GO-06 goroutines
Do:
```go
type Consumer struct {
    cancel context.CancelFunc
    done   chan struct{}
}

func (c *Consumer) Start(parent context.Context) {
    ctx, cancel := context.WithCancel(parent)
    c.cancel, c.done = cancel, make(chan struct{})
    go func() {
        defer close(c.done)
        c.run(ctx) // returns when ctx is cancelled
    }()
}

func (c *Consumer) Close() error {
    c.cancel()
    <-c.done
    return nil
}
```
Avoid: launching a goroutine that sends one RPC result on an unbuffered channel the caller reads immediately. Call the function directly. If concurrency is real, use `errgroup.WithContext` so the first failure cancels the rest.

Retry sleeps inside loops must honour cancellation: `select { case <-ctx.Done(): return; case <-time.After(backoff): }`.

Check: for every `go func`, name its owner, its stop signal and where it is awaited; run `go test -race`.

## GO-12 globals and exit
Do: `func main() { if err := run(os.Args); err != nil { fmt.Fprintln(os.Stderr, err); os.Exit(1) } }` with config and logger built in `run` and passed down. Avoid package-level `var cfg *Config` assigned during command setup.

Exception: registries populated once in `init` from constant data (for example a driver dialer) are acceptable when documented and never mutated afterwards.

## GO-13 error boundary
- Services translate errors to catalog errors (D-19); one interceptor maps catalog errors to transport codes. Models and stores return typed or sentinel errors and do not import the catalog or transport packages.
- Recovery interceptor first in the chain, so a panic in any other interceptor is also recovered.
- Map "not owned" to not-found for object-level authorization (SEC-02).

Check: a table test that feeds a domain error, a wrapped domain error, an unknown error and a panic through the interceptor chain and asserts the public code and message.

## GO-14 size signals (local preference)
Constructors with many positional dependencies hide coupling and make tests verbose. Options, in order: split the service by responsibility; group cohesive dependencies into a small struct; accept the size and record why. File length alone is not a defect; a file that mixes parsing, validation, persistence and upload usually is.

## GO-19 and GO-20 struct literals

Allowed (simple):

```go
users = append(users, User{ID: id, Name: name})
```

Avoid (complex):

```go
input.Participants = append(input.Participants, core.ParticipantInput{
    Agent: strings.ToLower(p.profile.Harness), AgentID: p.profile.ID,
    Name: p.profile.Name, Username: p.profile.Username,
    Role: p.profile.Role, Duty: p.duty, Model: p.profile.Model,
    KnowledgeRoot: p.profile.KnowledgeRoot, Languages: p.profile.Languages,
    Assigned: p.profile.Assigned, Workdir: p.checkouts[0].Dir,
})
```

Prefer:

```go
for _, p := range members {
    participant := core.ParticipantInput{
        Agent:         strings.ToLower(p.profile.Harness),
        AgentID:       p.profile.ID,
        Name:          p.profile.Name,
        Username:      p.profile.Username,
        Role:          p.profile.Role,
        Duty:          p.duty,
        Model:         p.profile.Model,
        KnowledgeRoot: p.profile.KnowledgeRoot,
        Languages:     p.profile.Languages,
        Assigned:      p.profile.Assigned,
        Workdir:       p.checkouts[0].Dir,
    }

    input.Participants = append(input.Participants, participant)
}
```

Check readability at call sites; follow GEN-06 for legacy code.
