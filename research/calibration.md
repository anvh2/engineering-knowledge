# Repository calibration (sanitized)
Date: 2026-11-28. Pinned revisions, paths, file lists and confidential findings are in research/private/ (git-ignored). Repository identities are withheld because they are employer repositories reviewed with explicit owner authorization.

## Scope
| Alias | Shape | Size | Tests | History |
| --- | --- | --- | --- | --- |
| Service A | Transactional gateway: gRPC + HTTP gateway, MySQL, CDC consumer, third-party callbacks | about 60 Go files | none | 23 commits |
| Service B | Content and aggregation service: gRPC + HTTP gateway, MySQL, Redis locks, Pub/Sub and Kafka consumers, batch jobs | about 330 Go files | 41 files, 19 packages | about 1000 commits |

Both use a shared CI template that is not in the repository. Lint configuration was therefore not inspectable.

Coverage of the review, first pass: entry points, config, persistence layer, state machine, transaction and lock code, callback and consumer paths, error boundary, selected services, test layout, documentation, commit history.

Second pass (same revisions), to write the team guide: every layer of Service B was sampled with exemplar files read in full (CLI and job flags, handler wiring, handlers, error catalog, services and caching, models, store and transactions, external clients, config, migrations, per-programme rules, backfill jobs, golden tests), and conventions were counted across all handler and test files. Examples: about 195 responses carry error codes in an HTTP 200 body, about 140 embed internal error text, about 110 return status errors, about 150 store calls sit in handlers, and 153 test functions use the standard library only. Third pass (same revisions), covering the areas the second pass skipped: the shared gRPC client defaults, downstream client wiring, the reward, attempt, submission and scoring flows, the question-type strategy registry, the programme providers, request-scoped memoization, the import pipeline (download, unzip, override, status handling), and outcome reads and caching. This added guide chapter 11, rules GO-15, DB-10 and SEC-09, and decisions D-15 and D-16. Fourth pass (same revisions) closed the remaining gaps: all nine question strategies and the shared retry policy; the learning service (test unlock ladder, generators); the model converters, including what the student-facing converter exposes; the exporter; the second, file-format importer; and the payment provider's HTTP client. This added GO-16, ARC-10, D-17, D-18 and lessons L-08 and L-09. Not reviewed: generated code and vendored libraries other than the shared gRPC client.

## Verification run (read-only)
- gofmt: A clean; B one file unformatted.
- go vet ./...: both pass.
- golangci-lint (default linters): A no findings; B 23 findings (14 errcheck).
- go test -race on B unit packages (integration package excluded because it writes to a database): all pass. Statement coverage is concentrated in the aggregation, crypto and authorization packages; many packages are at 0%.
- A has no tests to run.

## Classification
Established practice adopted as rules: GO-08, GO-13, DB-02 to DB-05, DB-08, SEC-01, SEC-02, SEC-07, SEC-08, MSG-01 to MSG-03, MSG-06, ARC-03, ARC-04, ARC-07.
Inconsistencies between the services: interface placement and DI style (D-02), test doubles (D-03), migration style (D-04), mutable globals.
Defects (rules added or tightened): log-and-return (GO-11); unjoined consumer goroutines and background contexts (GO-05, GO-06, MSG-05); silent message drops (MSG-04); skipped tests without issues (TST-05); untagged infrastructure tests and auto-migration (TST-06, DB-06); credentials and disabled TLS verification in tracked config (SEC-05, SEC-06); documentation drift and an unchecked dependency rule (ARC-05, ARC-06); missing tests for a money-moving state machine (TST-07).
Preferences, not standards: GO-14 size thresholds, DEL-05 commit format, TST-08 fakes over mocks.

Legacy patterns deliberately not canonized: producer-side interfaces for every service, package-level config globals, per-message background contexts, logging whole request objects.

## Limitations
Two services from one organization are a small sample; frequency in them is not evidence of owner approval. Shared library code was not reviewed. Production behaviour, dashboards and incident history were not available.
