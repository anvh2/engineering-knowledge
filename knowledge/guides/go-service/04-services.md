# 4. Services

## Shape (Keep)
```go
// Package enrollment owns who is enrolled in which course and what that unlocks.
package enrollment

type Service struct {
    cfg   Config      // only the section this service needs
    log   logr.Logger
    store store.Store
    cache cache.Cache
    clock func() time.Time
}

func NewService(cfg Config, log logr.Logger, st store.Store, c cache.Cache) *Service {
    return &Service{cfg: cfg, log: log.WithName("enrollment"), store: st, cache: c, clock: time.Now}
}
```
- One exported `Service` per domain package, built in one wiring function (`service.NewService`). The wiring groups services by module in dependency order.
- Pass the config **section**, not the whole `*Config`, so a reader can see which settings a service depends on.
- **Decide D-02**: one service exposes every service as an exported interface with a single implementation; the other returns concrete `*Service`. Interim default: return `*Service`, and let consumers declare small unexported interfaces when they need substitution (GO-03).
- **Avoid** type aliases kept "for backward compatibility" (`type BookService = Service`) once callers have moved. Delete them.
- Constructors with more than about six dependencies (GO-14) usually mean the service does two jobs. Split it, or group cohesive dependencies (`Deps struct{...}`).

## Services are stateless (Adopt, GO-16)
A service built once at startup is shared by every request and goroutine. It may hold dependencies and immutable configuration only. Per-request working state goes in a value created for that call:
```go
type Exporter struct { // shared: dependencies only
    store store.Store
    files Uploader
}

type exportRun struct { // one per call: owned by a single goroutine
    books  map[int64]*model.BookConfig
    topics map[int64]*model.Topic
    staged []*stagedActivity
}

func (e *Exporter) Export(ctx context.Context, activities []*model.Activity) (*Result, error) {
    run := &exportRun{books: map[int64]*model.BookConfig{}, topics: map[int64]*model.Topic{}}
    if err := e.load(ctx, run, activities); err != nil {
        return nil, err
    }
    return e.write(ctx, run)
}
```
**Avoid** today's exporter. It is a startup singleton that keeps request state in its own fields: maps that are never reset, and a slice that is reset at the start of each call. Two concurrent exports write the same map, which ends the process with `fatal error: concurrent map writes`; `recover` cannot catch it. They can also mix rows between two users' files. The importer has the same field layout, and today it is safe only because the import path builds a new processor for each event.

Constructors take their dependencies; they do not build them. **Avoid** a constructor that creates its own set of downstream clients (new gRPC connections) and returns `nil` on error, which leaves a nil service for the first caller to crash on.

## Inputs and results (Adopt)
Methods with more than three parameters take an input struct with its own validation, and return a result struct when they return more than one thing:
```go
type EnrollInput struct {
    ProfileID  uint64
    CourseCode string
    Source     string // idempotency scope
    Ref        string // idempotency key within Source
}

func (in EnrollInput) validate() error {
    switch {
    case in.ProfileID == 0:
        return errs.InvalidArgumentf("profile_id is required")
    case in.CourseCode == "":
        return errs.InvalidArgumentf("course_code is required")
    case in.Ref == "" || len(in.Ref) > MaxRefLength:
        return errs.InvalidArgumentf("ref is required (max %d)", MaxRefLength)
    }
    return nil
}
```
Give result types nil-safe getters (`func (r *Result) GetOrder() *Order`) when handlers chain them.

## Idempotent creates (Adopt, DB-05)
The pattern used for orders, worth copying for any create that clients may retry:
1. Look up by the business key `(source, ref)`. If found, compare the immutable fields: equal means return the existing record; different means a conflict error.
2. Insert. The unique index on `(source, ref)` settles races.
3. On a duplicate-key error, read the winner and apply step 1 again.

## Errors from services (Keep)
- Return catalog errors (`errs.ErrOrderNotOpen`) for outcomes the client can act on.
- Wrap everything else with context (`fmt.Errorf("load enrollment %d: %w", id, err)`) and return it; the boundary hides it (chapter 6).
- Translate store sentinels (`store.ErrNotFound`) into catalog errors in the service, not the handler.

## Caching (Keep, with fixes)
The cache-aside pattern is used for catalog data that changes only on publish:
```go
func (s *Service) CourseLessons(ctx context.Context, course string) ([]*model.Lesson, error) {
    key := fmt.Sprintf(keys.CourseLessons, course) // keys live in internal/constant/cache.go
    var lessons []*model.Lesson
    switch err := s.cache.Get(ctx, key, &lessons); {
    case err == nil:
        return lessons, nil
    case !errors.Is(err, cache.ErrMiss):
        s.log.Error(err, "cache get", "key", key) // a cache failure degrades to the database
    }
    lessons, err := s.store.Lessons().FindAll(ctx, model.NewLessonFilters().CourseEq(course))
    if err != nil {
        return nil, fmt.Errorf("find lessons for %s: %w", course, err)
    }
    if err := s.cache.Set(ctx, key, lessons, s.cfg.CatalogTTL); err != nil {
        s.log.Error(err, "cache set", "key", key)
    }
    return lessons, nil
}
```
- **Keep**: all key formats in one constants file, each with a comment naming its placeholders; a `:v2` suffix when the cached shape changes; TTL from config; the service-name key prefix set once at startup.
- **Adopt**: decide hit or miss by the error, not by `len(result) == 0`, which turns every empty list into a database query.
- **Avoid**: failing a read because `Set` failed, as some functions do today while others ignore Set errors with `_ =`. Pick the degrade-and-log behaviour above everywhere.
- **Avoid**: personal data (email addresses) in cache keys. Use internal IDs.
- Invalidate on publish (`DelByPattern` on the course prefix) in the same code path that changes the data, and test that path.
- **The key must encode every input that changes the result.** Never cache a result filtered by the caller's entitlement under a key that does not identify the caller. **Avoid** today's unit-activities cache: it keys on course, unit and activity types, but filters by a list of book configs that callers pass in, and one caller passes the student's allowed units. Whoever fills the cache first decides what everyone else sees until the TTL expires. Fix it by caching the unfiltered catalog data and applying the filter after the read.

## Request-scoped memo (Keep)
Within one request, the same read is often needed by several helpers: bookings, unit sets, attempts. `reader.Do(ctx, key, load)` memoizes it for the life of the context. It is not a cache: nothing is shared between requests and nothing expires.
- Install it once where the request or job item begins: `ctx = reader.With(ctx)`. Without it, `Do` simply loads.
- Concurrent callers of the same key wait for the first load. Errors are memoized too, so a failing dependency is called once per request, not once per helper.
- Build keys with the provided key builders, which include every input (profile, course, sorted IDs).
- Do not use it across a write you need to read back in the same request.

## Strategies and registries (Keep)
Behaviour that varies by type goes behind an interface with one implementation per type, looked up in a registry built once at startup:
- question types (evaluate, build answer, retry policy) embed a base type with defaults and override only what differs;
- programme kinds (curriculum, booking, schedule) implement one `Provider` interface.

Assert conformance at compile time: `var _ Provider = (*booking.Provider)(nil)`. A registry lookup for an unknown key returns an explicit fallback or an error. It must never return a nil interface the caller then calls.

Keep what strategies share in one place. The base type holds shared policy (retry rounds, completion). Shared rules such as answer normalization live in one function that every text-answer type calls (D-17). Today, gap-fill answers are compared after case, apostrophe and whitespace normalization, but unscramble answers only case-insensitively, so a double space or a curly apostrophe is wrong in one type and right in another. Gap fill also implements its correctness check twice, once in `Evaluate` and once in `SetAnswer`. Compute it once and store the result.

Check required inputs once, in the dispatcher, before calling the strategy. For example, submission evaluation rejects a question that has no attempt item, so strategies can rely on it.

## Audience-specific converters (Keep)
Model-to-proto converters are separate per audience. The student converter maps option IDs, values and types and never the correctness flags or accepted answers. Correct answers reach the app only in the response to a submitted answer. Keep this split; add a test that the student proto for each question type carries no answer key.

**Avoid** disabling behaviour by commenting it out (a streak bonus is commented out inside the score calculation, while the streak counters still run). Delete it, or put it behind a named config flag with a test for each setting.

## Module rules (Keep)
- A service may call services in earlier modules only (chapter 1).
- Exactly one service writes each aggregate table (ARC-07). Others ask it to refresh; they never update its rows.
- Per-programme behaviour goes through a resolver (`program.FamilyOf(code)`, a `Policy` per family), not string checks spread over services.

## Checklist
- [ ] New logic is in a service method with a test.
- [ ] Inputs are validated; errors are catalog errors or wrapped.
- [ ] A cache read degrades on cache failure, and its key is in the constants file.
- [ ] No import from a later module; no second writer for an aggregate.
