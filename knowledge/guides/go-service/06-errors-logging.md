---
title: Errors and logging
description: The error catalog, where errors are translated and logged, external call outcomes, the error boundary and logging practice.
group: development
capabilities: error-handling, logging
---
# 6. Errors and Logging

## Error Types

| Type | Defined in | Handling |
| --- | --- | --- |
| Catalog error | `pkg/erp` (GO-21) | Return stable client-facing codes and messages. |
| Domain sentinel | Owning package | Translated into catalog errors in the service layer. |
| Internal error | Originating layer | Logged once where it originates, hidden from clients. |

- Define reusable sentinel errors with `errors.New`; reuse dependency sentinels when they fit.
- Use `errors.Is` and `errors.As` for error inspection; avoid dynamic errors for predefined conditions.
- Preserve error chains when wrapping; add context once at the originating layer.
- Do not introduce redundant sentinel errors or wrappers; never silently discard errors.

## Error Catalog (D-12, TST-14)

```go
var (
    Success = ecode.New(1, "Success", "SUCCESS")
    Failure = ecode.New(2, "Internal server error", "FAILURE")

    // 22100-22199: attempts.
    ErrAttemptNotFound  = ecode.New(22100, "Attempt not found", "ERR_ATTEMPT_NOT_FOUND")
    ErrAttemptCompleted = ecode.New(22101, "Attempt is already completed", "ERR_ATTEMPT_COMPLETED")
)
```

- Group catalog errors in one `var ( ... )` block (GO-17); reserve and document numeric ranges per domain.
- Keep numeric codes and string keys unique, verified by a test over the catalog (TST-14).
- Preserve existing codes and contracts; never reuse retired codes or keys; do not mix code schemes in one service.
- Use concise, user-safe English messages; never expose identifiers, SQL, stack traces or upstream messages (ARC-09).

## Error Propagation (GO-11, GO-13, GO-18)

```go
enrollment, err := s.store.Enrollments().FindByID(ctx, id)
if errors.Is(err, gorm.ErrRecordNotFound) {
    return nil, errs.ErrEnrollmentNotFound
}
if err != nil {
    logger.Error(err, "Enrollments.FindByID")
    return nil, err
}
```

| Layer | Does |
| --- | --- |
| Store | Returns database errors with no logging and no translation. |
| Service | Checks special errors first with flat `if errors.Is`, translates known ones to catalog errors, logs every other error from a call it made (store, external, parsing) once, and returns it. |
| Service calling a service | Returns or maps the error without logging it again. |
| Handler | Passes service errors through; logs only errors from a store call it made directly. |
| Interceptor | Maps catalog errors to transport codes and non-catalog errors to the generic internal error; it does not log errors already logged below. |

- When a call returns only an error, scope it in the condition: `if err := s.store.Save(ctx, enrollment); err != nil { ... }` (D-52).
- Log an error that is handled and not returned (degraded path) where you handle it.
- Never log the same error at two layers.

## External Call Outcomes

Classify state-changing external calls:

- `Rejected`: confirmed rejection; record the failed outcome.
- `Ambiguous`: execution may have succeeded; preserve pending state and reconcile.
- `Unavailable`: confirmed request was not executed; retry when appropriate.

- Classify by the provider's documented guarantees, not HTTP status codes alone; treat unknown outcomes as ambiguous.
- Never treat timeouts or connection failures as confirmed rejection without evidence.
- Retry state-changing operations only when protected by idempotency or confirmed non-execution, reusing the same idempotency key.
- Reconcile ambiguous outcomes before creating independent attempts.

## Error Boundary (GO-13)

```go
server.WithUnaryInterceptors(
    server.RecoveryInterceptor(logger),
    server.ErrorInterceptor(logger),
)
```

- Centralize panic recovery and error mapping at execution boundaries; register recovery outermost.
- Map catalog errors to stable transport codes and bodies, following the service's error contract (ARC-09).
- Return generic internal errors for unexpected failures; handle cancellation and deadline expiry separately from internal errors.
- Keep gRPC and HTTP gateway contracts consistent; preserve the existing gateway envelope.
- Log panics with stack traces; never expose panic details to clients.
- Apply equivalent boundaries to consumers and jobs.

## Logging (OBS-04, OBS-05)

Use the injected `logr.Logger` and the project's context-aware helper (profile).

```go
logger := log.WithTracingContextValues(s.log, ctx).WithName("Service.ListCourseLessons").WithValues("course_code", courseCode)
```

For handled failures:

```go
if err := s.cache.Set(ctx, key, lessons, s.cfg.CatalogTTL); err != nil {
    logger.Error(err, "cache set failed")
}
```

- Derive the method logger once at the top of the method; never chain a logger inline at the call site.
- Name loggers `<Type>.<Method>`; use stable snake_case keys; attach shared identifiers once through `WithValues`.
- Use lowercase, concise messages that describe what actually happened; name the failed call.
- Pass the actual error as the first argument of `Error`. For a failure or anomaly without a Go error, pass nil with a descriptive message; never build an error with `errors.New` only to carry the message (D-46).
- Use `Info` for significant events, `V(n).Info` for verbose detail, `Error` for failures; not for expected business outcomes.
- Use metrics and tracing instead of routine start/end logs.
- Log identifiers, never complete requests, responses, configuration, credentials, tokens, payment details or sensitive personal data (OBS-04, SEC-10); do not rely on JSON tags to protect values from logging.
