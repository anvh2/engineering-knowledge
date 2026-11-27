# 9. Testing

## What must have tests (Adopt, TST-07)
- State machines: every allowed and forbidden transition.
- Money, scoring and grading calculations: boundary values (zero, maximum, rounding).
- Authorization: allowed caller, foreign caller, empty grant (fail closed).
- Idempotency: the same input twice gives one row; the same key with different data gives a conflict.
- Verification of external results: every mismatch case (reference, account, amount, currency).
- Every bug fix: a test that fails before the fix. A one-character filter change (`==` to `!=`) in a "fix" commit, with no test, is how a selection bug ships.
- Every strategy in a registry: one table per type for evaluate and retry policy. Nine question-type strategies and the score calculation currently have no tests.
- Config lookups that feed calculations: a missing entry must be an error or an explicit default with a test. **Avoid** reading a multiplier map by retry count, where a count beyond the configured keys silently yields 0 points.
- Cache behaviour for scoped data: two callers with different entitlements must not see each other's results.

A service that moves money and has no tests at all is the largest gap found in this calibration. Start with its pure functions: the transition tables and result verification need no database.

## Shape code for testing (Keep)
The best-tested service splits each decision into a pure function and a thin method that loads data and writes results. For example: how many tests the attended topics have earned, which sequences to grant, and the order of attended topics with a deterministic tie-break. The pure functions get table tests without fakes; the thin method gets one test with a fake store. Copy this split whenever logic and I/O meet.

## Unit test style (Keep)
- Standard library `testing` only. The reviewed repositories use no assertion library; keep it that way unless D-03 changes it.
- Table tests with `t.Run` and descriptive case names:

```go
func TestEnrollmentTransit(t *testing.T) {
    cases := []struct {
        from, to model.EnrollmentStatus
        ok       bool
    }{
        {model.EnrollmentPending, model.EnrollmentActive, true},
        {model.EnrollmentActive, model.EnrollmentPending, false},
        {model.EnrollmentEnded, model.EnrollmentActive, false},
    }
    for _, c := range cases {
        t.Run(fmt.Sprintf("%s->%s", c.from, c.to), func(t *testing.T) {
            e := &model.Enrollment{Status: c.from}
            err := e.Transit(c.to)
            if (err == nil) != c.ok {
                t.Fatalf("Transit(%s -> %s) error = %v, want ok=%v", c.from, c.to, err, c.ok)
            }
        })
    }
}
```
- Failure messages state got and want. Helpers call `t.Helper()` and fail fast with the setup step that failed (TST-09).
- Use an injected `clock` instead of `time.Now()` when behaviour depends on time.

## Test doubles (Keep; D-03)
- Hand-written fakes at consumer interfaces are the convention: an in-memory lock with an `expire()` method, a repository that returns deep copies the way a database reload would. They test semantics that mocks cannot (lease loss, concurrent writers, copy-on-read).
- Generated mocks exist for the wide store interface but no test uses them. Do not add mockgen-based tests without D-03; delete unused generated mocks.

## SQL shape tests (Keep)
To check the SQL that the ORM builds without a database, open GORM in dry-run mode with a recording logger and assert on the statements. This is useful for column lists, locking clauses and `WHERE` conditions on custom queries.

## Integration tests (Keep, TST-06)
- Live in `test/` with `//go:build integration` on every file, plus an untagged `doc.go` so the package stays lintable.
- Run with `go test -tags integration ./test/...` against a database you may write to. Say in the file's comment what it writes.
- Never connect to a database from an untagged test. **Avoid** `config.Load()` plus `AutoMigrate` in unit-test files, even behind `t.Skip()`.

## Golden tests (Keep)
Out-of-band scripts capture API responses for fixed test accounts and diff them against committed golden files:
- Read-only by default; `--update` rewrites the goldens; `--with-write` opts in to steps that create data.
- Capture output goes to an ignored `latest/` directory. Only accepted goldens are committed.
- Golden fixtures and scripts must not contain credentials. Personal identifiers belong only to dedicated test accounts.

## Skips (Adopt, TST-05)
```go
t.Skip("flaky on CI clock skew; ISSUE-1234 (owner: @team-learning)")
```
- No bare `t.Skip()`. The reason names a ticket and an owner.
- Skipping tests "to unblock the release pipeline" needs explicit approval and a follow-up ticket. One such commit skipped five tests, including tests in the authorization and crypto packages, and they are still skipped.
- Review skips monthly: `grep -rn 't.Skip' --include='*_test.go' .`

## Commands
```sh
go build ./... && go vet ./...
go test -race $(go list ./... | grep -v '/test$')   # unit tests, hermetic
go test -tags integration ./test/...                # writes to the configured database
```

## Checklist
- [ ] New behaviour and every bug fix have a test.
- [ ] Race detector passes on packages with goroutines.
- [ ] No new skip without a ticket; no untagged infrastructure test.
