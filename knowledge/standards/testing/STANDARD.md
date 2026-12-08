---
title: Testing standard
description: Rules for coverage, verification evidence, test placement, skipped tests, integration build tags, mocks, race detection and error codes.
group: quality
capabilities: quality
---
# Testing standard
Status: approved; calibrated 2026-11-28; owner approval D-01.

- TST-01 SHOULD cover changed behavior with appropriate tests, including relevant edge cases. [G3] (cal: gap)
- TST-02 SHOULD verify assertions actually detect the defect or regression they target. [G3]
- TST-03 SHOULD favor deterministic tests and behavior-focused assertions over implementation coupling. [Local approved policy D-01]
- TST-04 MUST report completion only with verification evidence: the commands run and their actual results; never present an unexecuted, skipped or failing check as passing. [Local approved policy D-30]
- TST-05 MUST NOT merge a `t.Skip` without a reason naming a tracking issue; skipping failing tests to unblock a release needs explicit approval and a follow-up. [Local approved policy D-30] (cal: gap)
- TST-06 MUST put tests that need real infrastructure behind a build tag (for example `//go:build integration`); default `go test ./...` stays hermetic and never writes to shared environments. [L2; Local approved policy D-30] (cal: mixed)
- TST-07 SHOULD give state machines, money and authorization checks and idempotency paths table-driven tests of allowed and forbidden cases. [Local approved policy D-01] (cal: gap)
- TST-08 SHOULD use generated mocks from the project's configured generator for dependency interfaces rather than hand-written mocks; packages that already use hand-written fakes keep them when changed (GEN-06). [Local approved policy D-03] (cal: mixed)
- TST-09 SHOULD have test helpers fail fast with a message that names the failed setup step. [G4]
- TST-10 SHOULD write tests with the standard `testing` package; Testify MAY be used. Do not mix assertion styles within one test file. [Local approved policy D-22]
- TST-11 MUST run affected build, lint, unit and integration checks, including impacted dependents; broaden checks when impact cannot be bounded. Full regression runs at the project-required reviewer or CI gate, not every developer retry. Critical changes (money, authorization, migrations, concurrency or shared contracts) require risk-specific negative and integration checks and broader regression when impact is uncertain. Required project gates still apply. [Local proposed policy #12; Local approved policy D-30]
- TST-12 MUST include race detection (`-race`) in the default unit test command. [Local approved policy D-30]
- TST-13 MUST track every test directory and fixture in version control; never list test directories in `.gitignore`. [Local approved policy D-30]
- TST-14 MUST verify that error-code numbers and string keys are unique, with a test over the error catalog. [Local approved policy D-30]
- TST-15 MUST place unit tests beside the code, in one `{file}_test.go` per `{file}.go`: do not gather several files' tests in one test file or spread one file's tests over several. A file that seems to need several test files is too complex; split the code (legacy code keeps its layout, GEN-06). [Local approved policy D-38]
- TST-16 MUST put integration, smoke and E2E tests and their shared fixtures under `tests/` (legacy services keep their existing directory, GEN-06). [Local approved policy D-39]

Evidence reuse: record repository, revision and dirty diff identity, affected scope, command, environment/toolchain, exit result and limitations. Reuse only evidence whose inputs and scope remain valid; invalidate on affected code, dependency, configuration, fixture or environment changes. Final acceptance requires evidence bound to the exact accepted revision. Never treat missing or skipped checks as passing.

Verification: run affected unit tests with `-race`; confirm each `t.Skip` has a reason and issue; show the tagged integration command; confirm no test path is git-ignored; confirm each unit test file pairs with a code file and integration, smoke and E2E tests sit under `tests/`.
