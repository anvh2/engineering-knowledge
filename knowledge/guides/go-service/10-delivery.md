---
title: Delivery
description: Commits, pull requests, CI and local verification, documentation upkeep, rollout order and code review.
group: operations
capabilities: ci-cd, delivery
---
# 10. Delivery

Branch names, commit format and merge request template: project profile (DEL-05, D-06).

## Changes and Commits (DEL-01, DEL-02)

- Deliver changes through pull or merge requests; never push to protected branches or bypass review.
- Keep commits focused, atomic and independently reviewable; split large changes into increments that build and pass tests.
- Include a body for non-trivial changes explaining problem, approach and impact.
- Avoid unrelated refactoring, formatting and dependency upgrades (GEN-06).
- Review configuration changes with the same rigor as code; never commit credentials, personal data, local configuration or temporary artifacts (SEC-05, SEC-11).

## Pull Requests

Use the repository's template. Every pull request covers:

- **Summary:** ticket, problem and intended outcome.
- **Changes:** behavior and affected components.
- **Notes:** decisions, trade-offs, limitations and compatibility.
- **Database Changes:** migrations, backfills, rollout stage and recovery plan.
- **Evidence:** commands run, actual results, and relevant API samples (TST-04, DEL-03).

- Keep each pull request to one objective; explain breaking changes and compatibility requirements.
- Identify changes to API contracts, protobuf fields, event schemas, and error codes.
- Include migration and backfill commands, with actual dry-run results for required backfills.
- Document unresolved risks and blocked verification; never report unexecuted checks as successful.
- Update the description when scope changes; resolve review findings before merging.

## CI and Local Verification (DEL-04, DEL-06, D-07)

- Use existing Makefile targets and CI commands with the repository's pinned Go, lint and generator versions; use the same lint configuration locally and in CI.
- Verify formatting, build, lint and tests (`-race` by default) before requesting review (TST-11, TST-12).
- Run integration tests when persistence or infrastructure changes; validate migrations against an empty database (DB-11).
- Run `govulncheck` and a secret scanner in CI (DEL-06).
- Regenerate protobuf, query and mock files with existing commands and verify they are current; never edit generated files.
- Fix lint findings at their source; never weaken lint configuration, disable tests, or exclude security checks globally (SEC-12).
- Use targeted `//nolint:<linter>` directives only with an explanation.

For the full verification gate, when equivalent repository commands are unavailable, use the commands below. Developers narrow package scope according to TST-11; do not bypass required CI gates.

```sh
go build ./...
go vet ./...
go test -race ./...
golangci-lint run ./...
govulncheck ./...
```

Run integration tests against dedicated test infrastructure:

```sh
go test -race -tags integration ./tests/...
```

## Documentation (ARC-06)

- Update documentation in the same pull request as the implementation.
- Keep `README.md` aligned with commands, configuration and workflows, and `docs/ARCHITECTURE.md` with module boundaries, dependencies and data ownership.
- Document new or changed CLI commands and flags, routes and RPC audiences, package structure, schemas and table ownership, test commands and build tags.
- Record significant architectural decisions in ADRs; keep one authoritative source per decision.
- Remove obsolete documentation; verify documented commands against the implementation; never document unimplemented functionality.
- Use English for technical documentation.

## Rollout

Use expand, backfill, contract for incompatible schema changes:

1. Deploy backward-compatible schema additions.
2. Deploy code that supports both old and new data shapes.
3. Run the backfill in dry-run mode.
4. Execute the backfill and verify data consistency.
5. Switch application reads to the new data shape.
6. Stop obsolete writes after all dependent versions are retired.
7. Remove obsolete schema in a subsequent deployment.

- Keep migrations compatible with every application version running during rollout; never remove schema still in use.
- Make backfills idempotent and resumable (`--from-id`); verify completeness before switching reads.
- Define rollback or forward-recovery procedures before deployment.
- Coordinate server, consumer and job deployments when contracts change; deploy compatible consumers before producers publish new event versions; keep decoders compatible with queued messages.
- Never rely on simultaneous deployments for correctness.
- Verify health, error rates, processing lag and data consistency after deployment.

## Code Review

Follow `knowledge/skills/code-review/SKILL.md` and the REV standard. Support findings with file and line references, separate blockers from suggestions, and never approve with unresolved blockers or without verification evidence.
