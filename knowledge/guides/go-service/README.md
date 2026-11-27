# Go service guide
A team handbook for building and changing Go backend services: gRPC and an HTTP gateway, MySQL, Redis, message consumers and batch jobs, all in one binary. The standards (`knowledge/standards/`) say *what* is required. This guide says *how we do it here*, with examples, exceptions and checklists.

Status: draft, from the 2026-11-28 calibration of two production services; owner approval pending (research/decisions.md). All code is original and synthetic. Package names such as `kit/logx` or `kit/cache` stand for the shared service kit your repositories already use; map them to the real import paths.

## How to read the tags
| Tag | Meaning | What you do |
| --- | --- | --- |
| **Keep** | Established convention in the reviewed services | Follow it in new code |
| **Adopt** | Done well in one service, missing in another | Use it in all new code; migrate old code when you touch it |
| **Avoid** | Exists in the code today and causes defects or confusion | Do not copy it; fix it when you change that code |
| **Decide** | Practices conflict; owner decision pending | Use the interim default given in the chapter |

## Chapters
1. [Layout and dependencies](01-layout.md): where code goes, package roles, dependency direction.
2. [Entry points and configuration](02-entrypoints-config.md): `main`, CLI commands, config loading, validation, secrets.
3. [Handlers](03-handlers.md): one file per RPC, the handler skeleton, authorization, the error contract.
4. [Services](04-services.md): constructors, input and result types, validation, caching, module rules.
5. [Persistence](05-persistence.md): models, state machines, the store, transactions, locks, migrations.
6. [Errors and logging](06-errors-logging.md): the error catalog, translation, what and how to log.
7. [Messaging, callbacks and jobs](07-async-jobs.md): consumers, third-party callbacks, reconciliation, backfills.
8. [Concurrency](08-concurrency.md): goroutines, locks, context.
9. [Testing](09-testing.md): unit, fakes, SQL tests, integration, golden tests, skips.
10. [Delivery](10-delivery.md): commits, merge requests, CI, rollout, the review checklist.
11. [Calling other services and handling files](11-external-calls.md): deadlines, retry policy, idempotency keys, no remote calls inside transactions, bounded downloads and archives.

## The rules new members break most often
1. Errors leave a handler one way: as a catalog error. Never put `err.Error()` in a response (chapters 3 and 6).
2. Log or return an error, not both (6).
3. Handlers stay thin: business rules and store queries live in services (3, 4).
4. A state change is validated against the transition table, under a row lock, in the transaction that writes it (5).
5. Every message handler must be safe to run twice (7).
6. Never drop a message with only a log line (7).
7. No goroutine without an owner, a stop signal and a wait (8).
8. Tracked config holds no secrets and no `skip_*_verify: true` (2).
9. No `t.Skip` without a reason and a ticket. Tests that touch real infrastructure sit behind a build tag (9).
10. When you change a command, route or package, update the README and architecture document in the same change (10).
11. Never call another service, or publish, from inside a database transaction. Every remote write has a deadline and an idempotency key (11).
12. A cache key encodes every input that changes the result, including who is asking (4).
13. Shared services hold no per-request state; create a per-call value instead (4).
