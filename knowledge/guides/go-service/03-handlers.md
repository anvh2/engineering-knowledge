# 3. Handlers

## Grouping (Keep)
- One gRPC service per audience: the app (students, customers), the back office, internal service-to-service, reports, sessions. Each has its own handler struct in `internal/handler/<audience>/`, embedded into the root server struct that registers them all.
- One RPC per file, named after the RPC. Shared helpers for an audience go in `<audience>/helpers.go`.
- Each handler struct embeds `api.Unimplemented<Service>Server` so new proto methods compile.

## The handler skeleton (Adopt)
A handler does five things: decode, identify the caller, authorize, call **one** service method, encode.
```go
func (h *AppHandler) GetLessonProgress(ctx context.Context, req *api.GetLessonProgressRequest) (*api.GetLessonProgressResponse, error) {
    if err := validateGetLessonProgress(req); err != nil {
        return nil, err // already a catalog INVALID_ARGUMENT error
    }
    caller, err := h.profiles.FromContext(ctx)
    if err != nil {
        return nil, errs.ErrUnauthenticated
    }
    progress, err := h.progress.LessonProgress(ctx, caller, req.CourseCode, req.LessonCode)
    if err != nil {
        return nil, err // services return catalog errors or wrapped internal errors
    }
    return &api.GetLessonProgressResponse{
        Code:    errs.Success.Code,
        Message: errs.Success.Message,
        Data:    convert.LessonProgress(progress),
    }, nil
}
```
The error interceptor (chapter 6) maps catalog errors to their codes and turns anything else into the generic internal error, logged once.

## The error contract (Decide D-11; interim default below)
Two styles exist today:

| Style | Example | Status |
| --- | --- | --- |
| Return the error: `return nil, errs.ErrNotFound` | most handlers added or changed since mid-2026 | **Interim default** for new handlers |
| Return a response with an error code in the body and a nil error: `return &Resp{Code: Failure.Code, Message: ...}, nil` | older handlers, most back-office handlers | **Avoid** in new code |

Never put internal error text into a response. **Avoid**: `Message: fmt.Sprintf("Failed to list activities: %v", err)`, which sends SQL and driver details to clients. More than 140 such sites exist today.

Changing an existing handler's style changes what clients see: HTTP status, gRPC code and body shape. Do it only with the client owners, behind a version, or as part of D-11.

## Caller identity and authorization (Keep, SEC-02)
- The caller comes from trusted gateway metadata in the context (`FromContext`), never from a request field. A request that carries a profile ID is valid only on internal or back-office APIs that are authorized separately.
- Object-level checks belong in the service: "does this caller own or have access to this course, order or unit?" Return not-found for objects the caller must not know about.
- Back-office permissions resolve to an identity with explicit grants. An empty grant means no access (fail closed).
- **Authorize before answering.** Load the parent object (attempt, order), check ownership, and only then return anything that depends on its children. **Avoid** today's order in one submit handler, which returns "already answered" for a question before checking that the attempt belongs to the caller. That tells any caller whether another user's attempt has a correct answer.
- Check the `found` result of every single-row read. `FindOne` returning `(nil, false, nil)` followed by a field access is a panic waiting for a deleted row.

## Validation (Adopt)
- Validate shape at the edge: required fields, lengths, enums, ID formats. Return `errs.InvalidArgumentf("lesson_code is required")`, which names the field.
- Validate business rules in the service: "the order is open", "the attempt is not completed".
- Put limits in named constants (`MaxRefIDLength`), shared with the migration that defines the column.

## Logging in handlers (Keep, with fixes)
```go
logger := logx.FromContext(h.log, ctx).WithName("AppHandler.GetLessonProgress")
```
- Name the logger `<Type>.<Method>` so log search maps to code.
- **Avoid** `WithValues("req", req)` on every handler. It logs whole requests, which may hold personal data and grows with every new field. Log the identifiers you need: `"course_code", req.CourseCode`.
- **Avoid** `logger.Info("Start")` on every call. Use tracing or metrics for call counts.
- Do not log an error you return: the interceptor logs it (GO-11).

## Thin handlers (Adopt, ARC-08; D-13)
Today about 30 handler files call the store directly (about 150 calls), and some compute scores, stars and rewards inline or run worker pools. New handlers call services only. When you change a fat handler, move the logic you touch into the service and add a service test.

Per-user Redis locks (`StartAttempt`, `SubmitAnswer`) are taken in handlers today. New locks belong in the service method that needs them (chapter 8).

## Checklist
- [ ] One RPC per file; handler under about 60 lines.
- [ ] Identity from context; object access checked in the service.
- [ ] Errors returned as catalog errors; no `%v` of an error in any response.
- [ ] No direct store access.
- [ ] Logged fields are identifiers, not whole messages.
