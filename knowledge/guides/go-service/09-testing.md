---
title: "Testing: coverage, unit tests and verification"
description: Required test coverage, testable design, table-driven unit tests, skipped tests and verification commands.
group: quality
capabilities: quality
---
# 9. Testing: Coverage, Unit Tests and Verification

Test doubles, SQL shape, integration, golden and E2E tests: chapter 9b.

## Required Test Coverage (TST-07)

- Test every allowed and forbidden state transition.
- Test monetary, scoring, and grading calculations, including zero values, limits, and rounding.
- Test authorization with permitted callers, unauthorized callers, and missing permissions; update the permission tests in the same change as the rule (SEC-03).
- Test idempotency with repeated requests and conflicting payloads using the same key.
- Test external result verification, including reference, account, amount, and currency mismatches.
- Add regression tests for every bug fix.
- Test every registered strategy and its evaluation and retry policies.
- Test missing configuration entries and explicit default values.
- Test cache isolation between callers with different permissions.
- Test transaction rollback, concurrent mutations, and database uniqueness constraints.
- Test duplicate message delivery, retry behavior, and processing claim ownership.
- Test that error-code numbers and keys are unique (TST-14).
- Prioritize business-critical behavior over coverage percentages.

## Testable Design

- Separate business decisions from I/O; extract deterministic rules into pure functions.
- Keep orchestration methods focused on loading data, invoking domain logic, and persisting results.
- Inject dependencies through constructors and a clock when behavior depends on time.
- Keep tests independent of execution order; test observable behavior, not implementation details.
- Avoid production abstractions introduced solely to satisfy tests.

## Unit Tests (TST-09, TST-10)

Prefer the standard library `testing` package; Testify is allowed, one style per file.

```go
func TestEnrollmentTransit(t *testing.T) {
    tests := []struct {
        name    string
        from    models.EnrollmentStatus
        to      models.EnrollmentStatus
        wantErr error
    }{
        {
            name: "pending to active",
            from: models.EnrollmentPending,
            to:   models.EnrollmentActive,
        },
        {
            name:    "active to pending",
            from:    models.EnrollmentActive,
            to:      models.EnrollmentPending,
            wantErr: models.ErrInvalidEnrollmentTransition,
        },
        {
            name:    "ended to active",
            from:    models.EnrollmentEnded,
            to:      models.EnrollmentActive,
            wantErr: models.ErrInvalidEnrollmentTransition,
        },
    }

    for _, tt := range tests {
        t.Run(tt.name, func(t *testing.T) {
            enrollment := &models.Enrollment{Status: tt.from}

            err := enrollment.Transit(tt.to)
            if !errors.Is(err, tt.wantErr) {
                t.Fatalf("Transit() error = %v, want %v", err, tt.wantErr)
            }

            want := tt.to
            if tt.wantErr != nil {
                want = tt.from
            }

            if enrollment.Status != want {
                t.Errorf("Status = %s, want %s", enrollment.Status, want)
            }
        })
    }
}
```

- Extend existing corresponding tests for regressions and edge cases; consolidate without losing assertions. Do not create empty tests.
- Name each unit test file after the code file it tests (`enrollment.go`, `enrollment_test.go`) and keep it in the same folder (TST-15).
- Keep the shared helpers of a package in the test file of the code they set up; if one code file seems to need several test files, split the code file.
- Use table-driven tests with descriptive case names, named fields, and `t.Run`.
- Use `errors.Is` and `errors.As` for error assertions.
- Verify returned results and resulting state; verify rejected operations leave state unchanged.
- Include actual and expected values in failure messages.
- Use `t.Fatal`/`t.Fatalf` when later assertions depend on success, `t.Error`/`t.Errorf` for independent ones.
- Call `t.Helper()` in helpers; use `t.Cleanup()`, `t.TempDir()` and `t.Setenv()`.
- Use `t.Parallel()` only when tests have isolated state and resources.
- Keep unit tests deterministic and free of external infrastructure; never use real-time sleeps to synchronize.

## Skipped Tests (TST-05)

```go
t.Skip("CI clock skew; ISSUE-1234 (owner: @team-learning)")
```

- Every skip states a reason and a tracking issue; temporarily disabled tests also name an owner.
- Require explicit approval before disabling tests to unblock CI or releases.
- Never silently disable security, authorization, or business-critical tests.
- Remove temporary skips when the issue is resolved and review them regularly.
- Distinguish temporary skips from intentional environment-specific skips.

## Commands (TST-11, TST-12)

Use existing Makefile targets and repository-defined CI commands first. Otherwise:

```sh
go build ./...
go vet ./...
go test -race ./...
go test -race -tags integration ./tests/...
golangci-lint run
```

Regenerate mocks when dependency interfaces change:

```sh
go generate ./...
```

- Use the Go, mock generator, and golangci-lint versions defined by the repository.
- Run build, lint and unit tests (with `-race`, the default command) proactively; run affected packages while developing and the full suite before submitting.
- Run integration tests when persistence or infrastructure behavior changes, and E2E tests in local or authorized QA environments (chapter 9b).
- Verify generated mocks after changing dependency interfaces.
- Report commands and actual results; report failed, skipped, and blocked steps explicitly (TST-04).
- Do not weaken tests or lint configuration to make CI pass.
