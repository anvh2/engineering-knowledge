---
title: Handlers
description: Handler structure and pattern, the business error contract, caller identity and authorization, validation and logging.
group: integration
capabilities: api, handlers
---
# 3. Handlers

## Structure

- Group gRPC services by audience when the service has several (profile).
- Omit audience grouping for simple services.
- Use one handler struct per audience and one file per API operation.
- Embed `api.Unimplemented<Service>Server` by value.
- Keep shared audience-specific helpers in `helpers.go`.

## Handler Pattern (ARC-08)

```go
func (h *Handler) GetLessonProgress(ctx context.Context, req *api.GetLessonProgressRequest) (*api.GetLessonProgressResponse, error) {
    logger := log.WithTracingContextValues(h.log, ctx).WithName("Handler.GetLessonProgress").WithValues("lesson_code", req.GetLessonCode())

    resp := &api.GetLessonProgressResponse{
        Code:    errs.Success.Code,
        Message: errs.Success.Message,
    }

    // Prefer protobuf validation when available.
    if err := validateGetLessonProgress(req); err != nil {
        return nil, err
    }

    caller, err := h.services.Profile().FromContext(ctx)
    if err != nil {
        return nil, errs.ErrUnauthenticated
    }

    logger = logger.WithValues("profile_id", caller.ProfileId)

    progress, err := h.services.Progress().LessonProgress(ctx, caller, req.GetLessonCode())
    if err != nil {
        return nil, err
    }

    if progress.IsEmpty() {
        logger.Info("progress is empty")
        return resp, nil
    }

    resp.Data = convert.LessonProgress(progress)
    return resp, nil
}
```

- Initialize the context-aware logger and success response at the beginning.
- Validate, resolve caller identity, call one service method, and map the response.
- A single store method with no business logic may be called directly instead of a pass-through service method; rules, transactions, several calls and external clients go through services (ARC-08).
- Prefer early returns; avoid unnecessary nesting.
- Keep handlers thin; target approximately 60 lines.
- Never start goroutines in handlers (GO-06).
- Extract affected business logic when modifying legacy fat handlers only when the change requires it (GEN-06).
- Propagate the incoming context.

## Error Contract (ARC-09, D-11)

- Follow the business error contract the service documents (profile): status errors, or HTTP 200 with a code in the body for business outcomes.
- Return the catalog errors the service layer produced (GO-13); handlers do not translate them again.
- Let interceptors map errors to transport codes.
- Never expose internal errors, SQL, or driver details, in any response field.
- Preserve existing client contracts unless explicitly approved.
- Use `errors.Is` and `errors.As` for wrapped errors.

## Identity and Authorization (SEC-02)

- Resolve caller identity from authenticated context, not request fields.
- Accept target profile IDs only through explicitly authorized APIs.
- Enforce endpoint permissions at the transport boundary and object-level access in services.
- Fail closed when permissions are missing.
- Authorize parent objects before exposing child data.
- Return not-found when object existence must remain confidential.
- Check errors, existence flags, and nullable results before dereferencing.

## Validation

- Validate request shape at the boundary and business rules in services.
- Handle nil requests safely.
- Prefer generated protobuf getters and validators.
- Return field-specific catalog validation errors.
- Use named constants for limits, aligned with database constraints.

## Logging (GO-11, OBS-04)

- Use the project's context-aware logging helper (profile); name loggers `<Type>.<Method>`.
- Use structured fields with snake_case keys; log identifiers, never entire requests, responses, or secrets.
- Do not log errors returned by services; they were logged where they originated or were translated.
- Log the error from a store call the handler makes directly, once, then return it.
- Use lowercase, concise log messages; avoid routine start/end logs.
