---
title: Entry points and configuration
description: Process entry points, CLI commands, configuration validation, secret handling and dependency lifecycle.
group: development
capabilities: backend, configuration
---
# 2. Entry Points and Configuration

## Entry Points

- Keep `main()` minimal: call `run(os.Args)`, report errors to stderr, and exit with code 1.
- `run(args []string) error` owns initialization, execution, and resource cleanup.
- Pass `args` through; do not re-read `os.Args`.
- Inject configuration and logger through constructors; avoid mutable globals (GO-12).
- Return errors instead of panicking. Wrap dependency errors with `%w` and meaningful context.
- Never silently discard initialization or registration errors.
- Handle shutdown through context cancellation. Keep deferred cleanup inside `run`, not `main`.

## Commands

- One CLI command per process role, with clear usage and side effects.
- Parse flags into typed parameters and pass them explicitly. Jobs must not depend on CLI context.
- Job flags and their defaults: chapter 7b.

## Configuration

- Use one root `Config` struct grouped by dependency.
- Use consistent `yaml`, `mapstructure`, and `json` tags where applicable.
- Apply defaults before decoding; document units and defaults.
- Call `Validate()` before initializing dependencies.
- Reject invalid durations, sizes, limits, and missing required values.
- Reject insecure settings outside local development (SEC-06).
- Use typed constants and `time.Duration` instead of magic numbers.
- Keep tunable durations and limits (delays, TTLs, batch sizes) in configuration, with a default in the loader, a `Validate()` check and the key in the shipped config files; keep constants for fixed protocol and schema limits (D-51).
- Avoid global configuration access and implicit environment lookups outside `config/`.

## Secrets (SEC-05, SEC-10, SEC-11)

- Load secrets from environment variables or secret stores; sandbox and test values too.
- Never commit credentials or personal data, or embed them in default configuration.
- Tag secret fields `json:"-"` (or use a redacting type) so no serializer can print them.
- Never print, log or dump the configuration in any environment when it contains secret fields.
- Rotate exposed credentials, even after removing them from Git.

## Dependency Lifecycle

- Initialize and reuse one client per downstream dependency.
- Take connection pool limits, lifetimes, timeouts, and retry policies from configuration (DB-07).
- Verify required dependencies using context-aware, bounded health checks.
- Propagate initialization errors with dependency-specific context.
- Propagate context through database and network operations.
- Cancel derived contexts and release initialized resources on failure or shutdown.
- Handle cleanup errors explicitly.
- Keep external clients in `internal/external/`.
