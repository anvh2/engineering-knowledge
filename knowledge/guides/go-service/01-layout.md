---
title: Layout and dependencies
description: Repository layout, dependency direction, recommended database tools, naming and verification commands for Go services.
group: architecture
capabilities: architecture
---
# 1. Layout and Dependencies

## Repository Layout

Create packages only when needed. Use this layout for service-oriented projects; explicit restructuring must meet the target layout. Retain nonconforming conventions only under approved scoped exceptions (GEN-06).

```text
cmd/                    Single binary, multiple CLI commands.
config/                 Configuration, defaults, Validate().
db/migrations/          Versioned SQL migrations (DB-24).
db/scripts/             One-off SQL repairs and backfills.
docs/                   Architecture, design notes, ADRs.
internal/
  handler/<audience>/   gRPC/REST handlers, one file per operation.
  service/<domain>/     Business logic, domain services, DTOs.
  models/               Persisted types, enums, transitions, query filters.
  store/                Repositories, queries, transactions.
  external/             External clients, one file per dependency.
  consumer/<transport>/ Message decoding, dispatch, retry, ack.
  job/                  Batch jobs and operational backfills.
  pkg/                  Internal utilities without domain logic.
    erp/                Error catalog, the error repository (GO-21).
pkg/                    Packages reusable outside this service.
tests/                  Integration, smoke and E2E tests and shared fixtures (TST-16).
tools/                  Code and tests that check the repository itself (ARC-11).
```

- Share dependency wiring across CLI commands (`server`, `consumer`, `job-x`).
- Omit audience grouping for simple services.
- Define service packages by domain or capability, not database table.
- Reuse models; introduce service DTOs only when necessary.
- Separate external protocols from domain-specific mapping.
- Isolate programme/tenant-specific rules in policies or resolvers.
- Keep unit tests beside implementation, one test file per code file (TST-15); put infrastructure-dependent tests behind a build tag (TST-06) and track every test directory (TST-13).

## Dependency Rules

```text
cmd -> handler/consumer/job -> service -> store -> models
                                   |  -> external
                                   |  -> models
```

- `cmd` owns wiring and process lifecycle.
- Services own business logic, error translation and transaction boundaries (GO-13).
- Stores own database access and transaction execution.
- Handlers call services; a single store call with no business logic may go to the store directly (ARC-08).
- Consumers may call services or dedicated event handlers, not gRPC/REST handlers.
- Models, stores, external clients, and utilities must not depend on higher-level layers.
- Pass configuration values explicitly to models.
- Define interfaces at the consuming package only when needed (GO-03).
- Follow documented domain module ordering; import earlier modules only.
- Enforce dependency boundaries through tests or CI (ARC-05).

```bash
go list -f '{{.ImportPath}} {{join .Imports " "}}' ./internal/service/...
```

## Database

- New services and repositories without a query or migration tool use the recommended tools: [go-queryset](https://github.com/jirfag/go-queryset) for type-safe queries and [golang-migrate](https://github.com/golang-migrate/migrate) for migrations (D-21).
- Reuse the configured tool; do not introduce a second tool unless migration is in scope (GEN-05, GEN-06).
- Use custom SQL only when necessary, with explicit columns and parameterized values (DB-01).
- Never expose raw database access outside stores.
- Review SQL repair scripts like migrations; give every migration a unique version (DB-11).
- Operational backfills require a CLI command with `--dry-run`.

```bash
migrate create -ext sql -dir db/migrations -seq <name>
```

## Naming and Implementation

- Packages: short, lowercase, meaningful domain nouns.
- Files: snake_case, one cohesive concept per file.
- Handlers: operation name (`get_unit_progress.go`).
- Generated files: `_generated.go` or `.gen.go`; never edit manually (GEN-05).
- Generate mocks only when used; remove unused mocks.
- Avoid `_test` in non-test filenames.
- Review non-generated files exceeding 1,000 lines (GO-14).
- Maintain one implementation per behavior; delete dead code (ARC-10).
- Share validation and persistence across input formats; separate parsing.
- Avoid unnecessary abstractions, wrappers, and duplicated logic.

## CLI and Verification

- Prefer existing Makefile targets, CLI tools, and generators (GEN-05).
- Inspect repository conventions before introducing tooling.
- Run build, lint and race tests before reporting (TST-11, TST-12); report actual results (TST-04).

Use when applicable:

```bash
go list ./...
go generate ./...
go test -race ./...
go test -race -tags=integration ./...
go vet ./...
```
