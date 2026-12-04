---
title: "Testing: test doubles, integration and E2E"
description: Generated mocks and how to use them, SQL shape tests, build-tagged integration tests, and E2E and golden tests.
group: quality
capabilities: quality
---
# 9b. Testing: Test Doubles, Integration and E2E

## Test Doubles (TST-08, D-03)

- Generate mocks with the project's configured generator (profile): GoMock or mockery. Prefer GoMock for new repositories.
- Do not hand-write mocks or stubs for an interface the generator can mock (GEN-05). retain hand-written fakes only when justified by the configured testing approach or an approved exception (GEN-06).
- When the generated mocks a test needs do not exist yet, keep the unit tests of pure logic, leave the dependency-mocked tests until the mocks are generated, and report the gap (D-55).
- Standardize on one generator per repository and pin its version.
- Define generation through `go:generate`, the generator's config file, or Makefile targets.
- Generate mocks from existing dependency interfaces; keep them in the repository's mocks packages and commit them.
- Regenerate whenever source interfaces change; never modify generated mocks by hand.
- Do not add test-only methods to production interfaces.
- Configure expectations explicitly per test case; verify interactions only when relevant to the behavior.
- Avoid overly permissive expectations that hide unexpected calls.
- Use integration tests for database constraints, transactions, distributed locks, and other infrastructure behavior.
- Remove unused mocks and obsolete fixtures; verify in CI that generated mocks are current.

### Mock Generation

Use existing mock generation commands before introducing new ones. Example using GoMock:

```go
//go:generate mockgen -source=enrollment.go -destination=mocks/enrollment_generated.go -package=mocks
```

```sh
go generate ./...
```

### Mock Usage

```go
func TestServiceGetEnrollment(t *testing.T) {
    ctrl := gomock.NewController(t)
    enrollments := mocks.NewMockEnrollmentStore(ctrl)
    st := mocks.NewMockStore(ctrl)
    st.EXPECT().Enrollments().Return(enrollments).AnyTimes()

    const id int64 = 1001

    want := &models.Enrollment{
        ID:     id,
        Status: models.EnrollmentActive,
    }

    enrollments.EXPECT().
        FindByID(gomock.Any(), id).
        Return(want, nil).
        Times(1)

    svc := enrollment.NewService(enrollment.Config{}, logr.Discard(), st, nil)

    got, err := svc.GetEnrollment(context.Background(), id)
    if err != nil {
        t.Fatalf("GetEnrollment() error = %v, want nil", err)
    }
    if got.ID != want.ID {
        t.Errorf("ID = %d, want %d", got.ID, want.ID)
    }
}
```

- Create a separate mock controller for each test or subtest.
- Inject generated mocks into the actual component under test; never test the mock itself.
- Use exact argument matching for business-critical inputs; `gomock.Any()` only for irrelevant ones.
- Use `DoAndReturn` when dependency behavior requires dynamic results.
- Enforce call ordering only when ordering is part of the required behavior.

## SQL Shape Tests

- Use the ORM's dry-run mode to inspect generated SQL without executing queries.
- Verify required predicates (including soft-delete filters), selected columns, ordering, limits, and locking clauses.
- Verify bound arguments separately from SQL; avoid brittle assertions on formatting and whitespace.
- SQL shape tests never replace database integration tests.

## Integration Tests (TST-06, TST-13)

- Put integration, smoke and E2E tests in `tests/` (TST-16; retain the existing directory only with an approved scoped exception).
- Put `//go:build integration` on every integration test file and add an untagged `doc.go`.
- Track every test directory in Git; never list one in `.gitignore`.
- Use dedicated test databases and isolated resources; never connect to production infrastructure.
- Apply the actual SQL migrations before running; never use auto-migration as a substitute.
- Document required dependencies and configuration; create and clean up data within each test, with unique identifiers.
- Verify constraints, rollback, row locks, and concurrent writes against actual dependencies.
- Never connect to external infrastructure from untagged unit tests.

## E2E and Golden Tests (TST-11, AUT-03)

- Run E2E tests proactively in local environments, or in QA environments you are explicitly authorized to use, with isolated test data and test accounts only.
- Use committed golden files for stable API contracts and deterministic outputs; normalize nondeterministic values.
- Keep capture scripts read-only by default; require `--update` to replace golden files and `--with-write` to run mutating operations.
- Store captured output in an ignored `latest/` directory; commit only reviewed golden files and never update them in CI.
- Never include credentials, tokens, or personal data in fixtures (SEC-11); review golden changes as contract changes.

Keep shared mocks and fixtures in test-only packages; ensure release builds do not import them or embed their assets. Use build constraints for development-only seams.
