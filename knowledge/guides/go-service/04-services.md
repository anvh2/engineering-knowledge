---
title: Services
description: Service structure, inputs, data access, error translation, idempotent creates, caching, strategies and method naming.
group: development
capabilities: backend, service-design
---
# 4. Services

## Structure

```go
package enrollment

type Service struct {
    cfg   Config
    log   logr.Logger
    store store.Store
    cache cache.Cache
}

func NewService(cfg Config, logger logr.Logger, store store.Store, cache cache.Cache) *Service {
    return &Service{
        cfg:   cfg,
        log:   logger.WithName("enrollment"),
        store: store,
        cache: cache,
    }
}
```

- One exported `Service` per domain package; wire services centrally in dependency order.
- Inject dependencies; never initialize clients inside constructors.
- Pass only the required configuration section.
- Return concrete `*Service`; define small interfaces at consuming packages (GO-03, D-02).
- Remove obsolete type aliases and compatibility wrappers when the change touches them (GEN-06).
- Do not add a service method that only wraps one store call; the handler calls the store (ARC-08).
- Review constructors exceeding six dependencies (GO-14).

## State and Concurrency (GO-16)

- Services are shared across requests: fields hold dependencies and immutable configuration; per-request state lives in locals or per-call structs; never store request contexts.

## Orchestration (D-47)

```go
if policy.Overdue(enrollment, now) {
    return s.expire(ctx, tx, enrollment)
}
return tx.SaveEnrollment(ctx, enrollment)
```

- Keep orchestration flat: a branch is a named rule and one call; the called method owns its condition's writes and logging.
- Put domain rules on entity state in a `policy` package as named pure functions; services call them instead of inline multi-clause conditions or private predicates.
- Split services by responsibility, not by caller: rules in `policy`, a reconciliation loop in its own service, risk detection and its evidence in another.

## Inputs and Results

Use input structs for methods with more than three parameters, excluding context. Use result structs for multiple business outputs.

```go
package enrollment

type EnrollInput struct {
    ProfileID  int64
    CourseCode string
    Source     string
    Ref        string
}

func (in EnrollInput) validate() error {
    switch {
    case in.ProfileID == 0:
        return errs.InvalidArgumentf("profile_id is required")
    case in.CourseCode == "":
        return errs.InvalidArgumentf("course_code is required")
    case in.Source == "":
        return errs.InvalidArgumentf("source is required")
    case in.Ref == "":
        return errs.InvalidArgumentf("ref is required")
    case len(in.Ref) > MaxRefLength:
        return errs.InvalidArgumentf("ref exceeds maximum length of %d", MaxRefLength)
    }

    return nil
}
```

- Validate service inputs before processing; a `switch` over input fields is fine for validation. Handling returned errors uses flat `if` checks (GO-18).
- Enforce business invariants and object-level authorization.
- Use named types and constants instead of ambiguous primitive values.
- Provide nil-safe result getters only when needed.

## Data Access

- Access data through store methods that describe query intent, built with the project's query tool (profile, D-21); avoid N+1 queries and extra round trips.

## Errors (GO-11, GO-13)

- Translate store and dependency errors into catalog errors here, in the service layer.
- Log an error once where it originates (a store, external or parsing call made in this method) or where you translate it; callers do not log it again.
- Return errors from other service methods unchanged and unlogged; they were logged already.
- Do not log expected business outcomes (not found, conflict) as errors.
- Use `errors.Is` and `errors.As` for error inspection; never return success after a failed required operation.

## Transactions and Idempotency (DB-05, DB-10)

- Services own transaction boundaries (chapter 5b); no network calls inside transactions; uniqueness comes from database constraints.

For retryable create operations:

1. Look up the business key (`source`, `ref`).
2. Return the existing record if immutable inputs match; otherwise return a conflict.
3. Insert with a database unique constraint.
4. On duplicate-key errors, reload the winning record and compare inputs using a valid transaction context.

Scope idempotency keys to the appropriate business and authorization boundary.

## Caching

Use cache-aside for cacheable reads.

```go
package lesson

func (s *Service) ListCourseLessons(ctx context.Context, courseCode string) ([]*models.Lesson, error) {
    logger := log.WithTracingContextValues(s.log, ctx).WithName("Service.ListCourseLessons").WithValues("course_code", courseCode)

    var lessons []*models.Lesson

    key := fmt.Sprintf(keys.CourseLessons, courseCode)
    err := s.cache.Get(ctx, key, &lessons)
    if err == nil {
        return lessons, nil
    }
    if err != nil && !errors.Is(err, redis.Nil) {
        logger.Error(err, "cache get failed")
    }
   
    lessons, err = s.store.Lessons().FindByCourseCode(ctx, courseCode)
    if err != nil {
        logger.Error(err, "failed to find lesson by course_code")
        return nil, err
    }

    if err := s.cache.Set(ctx, key, lessons, s.cfg.CatalogTTL); err != nil {
        logger.Error(err, "cache set failed")
    }

    return lessons, nil
}
```

- Centralize key formats and TTLs (profile); version keys when cached schemas change.
- Detect hits by error, not result length; on cache failure, log and fall back to the database.
- Keys include every result-affecting input and the caller's authorization scope, never personal data; prefer caching unfiltered data and filtering per caller.
- Invalidate affected keys after commit; test cache consistency.

## Request-Scoped Memoization

- Use the project's memoization helpers (profile), once per request or job item; key by every result-affecting input, deduplicate concurrent loads, memoize errors, and never reuse results after writes.

## Strategies and Registries

- Use strategies only when behavior genuinely varies by type or policy; build registries once at startup and never mutate them.
- Validate inputs before dispatch; unknown keys get an explicit fallback or error; share common behavior and assert conformance at compile time.

```go
var _ Provider = (*booking.Provider)(nil)
```

## Domain Boundaries (ARC-07)

- Follow documented module dependency ordering; one authoritative service writes each aggregate.
- Delegate aggregate mutations to its owning service; resolve programme-specific behavior through policies.
- Keep audience-specific response converters separate; never expose restricted fields through them.
- Delete disabled behavior or use named feature flags with tests.

## Method Naming

- Name service methods by business intent: `Get` for one result, `List` for collections, `Create`/`Update`/`Delete` for CRUD, domain verbs for actions (`EnrollStudent`, `SubmitAnswer`).
- Reserve `FindBy<Field>` for store queries.
- Avoid generic names (`Process`, `Handle`, `Execute`, `Do`) and redundant ones (`GetLessonList`, `CreateNewLesson`).
