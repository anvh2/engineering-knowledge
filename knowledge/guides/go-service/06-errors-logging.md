# 6. Errors and logging

## Three kinds of error (Keep)
| Kind | Defined in | Example | Reaches the client as |
| --- | --- | --- | --- |
| Catalog error: the client can act on it | `internal/errs` (or `erp`) | `ErrOrderNotOpen`, `InvalidArgumentf(...)` | its stable code and message |
| Domain sentinel: a caller in our code branches on it | the owning package | `store.ErrNotFound`, `payment.ErrAmbiguous` | translated by the service into a catalog error |
| Internal error: anything else | wrapped where it happens | `fmt.Errorf("load lesson %d: %w", id, err)` | the generic internal error; logged once |

## The catalog (Keep, with fixes)
```go
var (
    Success = ecode.New(1, "Success", "SUCCESS")
    Failure = ecode.New(2, "Internal server error", "FAILURE")

    // 22100-22199: attempts
    ErrAttemptNotFound  = ecode.New(22100, "Attempt not found", "ERR_ATTEMPT_NOT_FOUND")
    ErrAttemptCompleted = ecode.New(22101, "Attempt is already completed", "ERR_ATTEMPT_COMPLETED")
)
```
- Reserve a numeric range per domain (for example 1000s for profiles, 22100s for attempts) and write the range in a comment above its block.
- **Decide D-12**: the other service uses HTTP-like numbers (404, 409) with a string `error_code`. Interim default: keep each service's existing scheme; never mix both in one service.
- Every code and every string key is unique. **Avoid** duplicates: one catalog today assigns 22103 to two different errors. Guard it with a test:

```go
func TestCatalogCodesUnique(t *testing.T) {
    seen := map[int32]string{}
    for name, e := range errs.All() { // All returns the exported catalog by name
        if prev, dup := seen[e.Code()]; dup {
            t.Errorf("code %d used by %s and %s", e.Code(), prev, name)
        }
        seen[e.Code()] = name
    }
}
```
- Messages are user-safe English sentences. They never include IDs, SQL or upstream text.

## External-call outcomes (Adopt)
Classify the result of every call that changes state elsewhere:
- **Rejected**: the other side definitely refused. Record it as failed; a retry may use a new attempt.
- **Ambiguous**: it may have acted (timeout, connection reset, 5xx after send). Never record a failure. Leave the record pending and let reconciliation ask (chapter 7).
- **Unavailable**: we did not send. Safe to retry now.

## The boundary (Keep, GO-13)
```go
server.WithUnaryInterceptors(
    errs.RecoveryInterceptor(log), // first: turns a panic anywhere below into Failure, with the stack
    auditInterceptor,
    errs.ErrorInterceptor(log),    // maps catalog errors; logs and hides everything else
)
```
The HTTP gateway error handler renders the same body shape as successful responses (`success`, `code`, `message`) and replaces unknown errors with the generic message.

## Handle once (Adopt, GO-11)
```go
// store: return, do not log
return nil, fmt.Errorf("find enrollment %d: %w", id, err)

// service: translate or wrap, do not log
if errors.Is(err, store.ErrNotFound) {
    return nil, errs.ErrEnrollmentNotFound
}
return nil, fmt.Errorf("end enrollment: %w", err)

// boundary: logs once, with the method name
```
Log inside a service only when the service **handles** the error and carries on: a cache failure that degrades, one failed item in a batch, a best-effort notification.

## Logging conventions (Keep)
- The logger is `logr.Logger` from the kit, built from config. Derive per call: `logx.FromContext(s.log, ctx).WithName("Service.Method")`, which attaches trace IDs.
- Keys are snake_case and stable: `order_id`, `profile_id`, `course_code`, `provider`. Use `WithValues` once for the identifiers of the whole method.
- Messages are lower-case and say what happened: `"failed to load order"`, `"payment result processed"`. They must match what the code did (OBS-05). **Avoid** "recorded as rejected" when nothing was recorded.
- Pass the error as the first argument of `Error`. **Avoid** `logger.Error(nil, ...)` for real errors, and `logger.Error(err, ...)` when `err` is nil at that point.
- Never log secrets, tokens, card or payment data, full requests or responses, email addresses or phone numbers (OBS-04). Tag sensitive struct fields `json:"-"` so they cannot leak through `%v`, logs or event payloads.

## Checklist
- [ ] New client-facing outcomes have a catalog entry in the right range; the uniqueness test passes.
- [ ] No function both logs and returns the same error.
- [ ] External-call errors are classified as rejected, ambiguous or unavailable.
- [ ] Log keys are snake_case identifiers; no personal data.
