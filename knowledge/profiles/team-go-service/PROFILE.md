---
title: Team Go service profile
description: Stack, recommended and legacy tools, layout, logging, error contracts and delivery conventions of the team's Go services.
group: development
capabilities: backend, go-service
---
# Project profile: team Go services (draft)
The stack, tools and conventions of the team's Go backend services. The guide (knowledge/guides/go-service/) describes reusable patterns; this profile says which tools and names implement them here (D-25). Where a repository's own README or agent spec is more specific, it wins for that repository. Legacy code keeps its existing conventions when changed (GEN-06).

## Stack
- One binary per service with CLI commands for each process role (`server`, consumers, jobs).
- gRPC with an HTTP gateway; protobuf contracts in a shared proto repository.
- MySQL through GORM; Redis for cache, advisory locks and counters; Kafka with Debezium CDC, and a Pub/Sub event hub.
- The shared service kit supplies the server, interceptors, logging, cache, locker, Kafka consumer, gRPC connection factory and the `ecode` error type.

## Tools (D-21, D-27)
New services and new repositories use the recommended tool. Legacy services, and changes to legacy code, keep the tool already configured (GEN-06).
| Area | Recommended (new services) | Also in use (legacy) |
| --- | --- | --- |
| Queries | go-queryset generated querysets (`// gen:qs` plus `go:generate goqueryset`) | shared generic repository with generated typed filters and updaters; never add a second tool |
| Migrations | golang-migrate, sequential SQL files (guide ch. 1); unique versions, validated on an empty database in CI (DB-11) | existing migration directory and naming |
| Mocks | GoMock (`go.uber.org/mock/mockgen` via `go:generate`, `mocks/` package), version pinned (TST-08) | mockery (`.mockery.yaml`, `mocks/<pkg>`, expecter API) |
| Assertions | standard `testing` (TST-10) | Testify; one style per file |
| Lint | golangci-lint with a config in the repository; no global security exclusions (SEC-12) | the repository's existing config |

## Conventions
- **Layout:** `cmd/`, `config/`, `internal/{handler,service,models,store,external,consumer,job,pkg}`, migrations under `db/migrations/` or `database/migration/`, integration tests in `tests/` with `//go:build integration` and an untagged `doc.go` (legacy services keep their existing directory).
- **Handlers:** one struct per audience (`app`, `internal`, back office, report), one file per RPC named after it, `api.Unimplemented<Service>Server` embedded by value, shared helpers in `helpers.go`.
- **Logging:** inject `logr.Logger`; derive once per method: `logger := log.WithTracingContextValues(s.log, ctx).WithName("Type.Method")`, then `logger.Error(err, "Store.Method")` naming the failed call (GO-11, GO-18).
- **Errors:** client-facing codes in the service's error catalog package (`internal/errs` or `internal/erp`), built with `ecode`; one numeric scheme per service (D-12); a uniqueness test over the catalog (TST-14).
- **Business error contract (D-11):** each service follows its documented contract, either status errors mapped by the gateway or HTTP 200 with `Code`/`Message` in the body for business outcomes. A new service records its contract in its README before the first handler.
- **Models:** typed string statuses stored as `VARCHAR` using `UPPER_SNAKE_CASE` values (DB-20); `datatypes.JSONType[T]` and `JSONSlice[T]` for typed JSON (DB-21); auto-increment internal keys and separate Snowflake `uid` values generated in services, stored as `BIGINT` and exposed as decimal strings for JavaScript clients (DB-15). Existing services retain established storage and API contracts (GEN-06).
- **Caching and memoization:** key formats centralized in `internal/constant/cache.go`; request-scoped memoization through the existing `reader.With(ctx)` and `reader.Do(ctx, key, load)` helpers.
- **gRPC clients:** build connections with the shared kit's connection factory once at startup. Until D-15 is resolved, pass per-call deadlines and retry options, because the kit's defaults retry non-transient codes and skip certificate checks.
- **Jobs:** `--dry-run` (default true), `--batch-size`, `--from-id`, `--to-id`, `--concurrency` (default 1).

## Delivery
- Branches: `feat/<TICKET>-short-topic`, `fix/<TICKET>-short-topic`, `chore/<TICKET>-short-topic`.
- Commit subject: `[TICKET] type: imperative summary`; `[NO CARD]` only for untracked maintenance. Body for non-trivial changes (DEL-05; the general convention is still open as D-06).

```text
[ABC-123] fix: compute submitted round per attempt status
```
- Merge requests use the repository template: Summary, Changes, Notes, Database Changes, Evidence.
- Commands: use the Makefile targets when they exist; otherwise `go build ./...`, `go vet ./...`, `go test -race ./...`, `go test -race -tags integration ./tests/...`, `golangci-lint run ./...`, `go generate ./...`, `govulncheck ./...`.
