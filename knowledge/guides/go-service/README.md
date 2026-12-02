---
title: Go service guide
description: Index of the Go service guide with its chapters, the rules it applies most and the code style.
group: development
capabilities: backend, go-service
---

# Go Service Guide

Reusable patterns for building and maintaining Go backend services with gRPC, an HTTP gateway, a relational database, Redis, message consumers, and batch jobs. Status: approved; approved decisions are recorded in research/decisions.md.

The standards (`knowledge/standards/`) say what is required. This guide shows how, with owner-approved examples. The project profile (`knowledge/profiles/team-go-service/PROFILE.md`) names the tools, paths and conventions a project uses; it wins where it is more specific.

## Usage

- Load only the chapters relevant to the current task, plus the project profile.
- New code follows this guide and the profile; changes to legacy code follow that code's conventions with minimal scope (GEN-06).
- Prefer the project's generators and existing implementations over new abstractions (GEN-05).
- Follow repository-specific requirements when they are more restrictive; resolve conflicts before implementation.
- Treat code examples as reference patterns, not standalone implementations.
- Use skills in `knowledge/skills/` for execution and verification workflows.

## Chapters

| Chapter | Scope |
| --- | --- |
| [01. Layout and Dependencies](01-layout.md) | Package structure, dependency direction, naming. |
| [02. Entry Points and Configuration](02-entrypoints-config.md) | Lifecycle, CLI commands, configuration, validation, secrets. |
| [03. Handlers](03-handlers.md) | Handler structure, validation, authorization, error contract. |
| [04. Services](04-services.md) | Dependency injection, business logic, errors, caching, strategies. |
| [05. Persistence: Models and Stores](05-persistence.md) | Models, stores, state machines, constraints. |
| [05b. Transactions, Locks and Migrations](05b-transactions-migrations.md) | Go transaction-scoped stores. |
| [Database Transactions and Migrations](../database/transactions-migrations.md) | Shared transaction and migration practices. |
| [Schema Design and Naming](../database/schema-design.md) | Naming, keys, constraints, indexes and engine adaptations. |
| [Schema Comments and Example Data](../database/schema-documentation.md) | SQL comment patterns and example data across SQLite, PostgreSQL and MySQL (DB-23). |
| [06. Errors and Logging](06-errors-logging.md) | Error catalog, where errors are translated and logged, interceptors. |
| [07. Messaging and Callbacks](07-async-jobs.md) | Outbox, consumers, third-party callbacks. |
| [07b. Reconciliation and Batch Jobs](07b-reconciliation-jobs.md) | Reconciliation, backfills, job flags. |
| [08. Concurrency](08-concurrency.md) | Context, goroutine lifecycle, locks, shared state. |
| [09. Testing](09-testing.md) | Required coverage, unit tests, skips, commands. |
| [09b. Test Doubles, Integration and E2E](09b-test-doubles-integration.md) | Generated mocks, SQL shape, integration, golden and E2E tests. |
| [10. Delivery](10-delivery.md) | Pull requests, CI, documentation, rollout. |
| [11. External Services](11-external-calls.md) | Client policies, idempotency, side effects, transaction propagation. |
| [11b. HTTP Clients and Files](11b-http-files.md) | HTTP clients, downloads, archives, temporary files. |

## Rules This Guide Applies Most

| Area | Rules |
| --- | --- |
| Architecture | Thin handlers, direct single store calls allowed (ARC-08); project error contract, no internal text (ARC-09); single writer (ARC-07) |
| Errors and logging | Log once at origin or translation (GO-11); translate in services (GO-13); flat `if` checks (GO-18); identifiers only (OBS-04) |
| Data | Atomic invariants (DB-02), locked transitions (DB-03), idempotency (DB-05), no remote writes inside transactions (DB-10), configuration-backed pools (DB-07), unique migrations (DB-11), explicit IDs (DB-15), enum values (DB-20) |
| Messaging | Outbox (MSG-02); idempotent consumers (MSG-03); retries and dead letters (MSG-04); lifecycle (MSG-05); shared consumer (MSG-08) |
| Concurrency | Owned goroutines, none fire-and-forget on request paths (GO-06); caller context (GO-05); no per-request state in shared objects (GO-16) |
| Security | Authorization (SEC-02); secrets and personal data (SEC-05, SEC-10, SEC-11); TLS (SEC-06); callbacks (SEC-07); bounded input (SEC-09); security lint (SEC-12) |
| Testing and delivery | Generated mocks (TST-08); stdlib or Testify (TST-10); build-tagged integration (TST-06); race by default (TST-12); evidence (TST-04, DEL-03); govulncheck and secret scan (DEL-06) |

## Code Style

- Follow `gofmt` and the repository's golangci-lint configuration.
- Prefer clear, idiomatic, and concise Go code.
- Keep function signatures, method calls, and logger initialization on single lines when readable.
- Use multiline formatting when required for readability or by the formatter.
- Group related variable declarations in `var ()` blocks (GO-17).
- Avoid unnecessary blank lines and intermediate variables.
- Comment only a non-obvious reason or constraint; never restate a name, and keep doc comments to a line or two (D-53).
- Use early returns to reduce nesting.
- Use descriptive names that express business intent, for functions as well as types, files and packages; avoid vague names such as `followUp` (D-53).
- Avoid redundant wrappers, generic frameworks, and premature abstractions.
- Never manually modify generated code.
