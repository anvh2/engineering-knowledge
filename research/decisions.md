# Decision register
Calibration date: 2026-11-28. Independent review: research/reviews/claude-review.md. Evidence is kept in research/private/ (git-ignored).

## Approved by the owner (2026-11-28)
Rules that implement these decisions cite "Local approved policy" with the decision ID.

| ID | Decision | Implemented in |
| --- | --- | --- |
| D-03 | Test doubles: prefer generated mocks from the project's configured generator over hand-written implementations. Legacy packages that already use hand-written fakes keep them when changed. | TST-08, guide ch. 9b, profile |
| D-08 | No credentials in tracked files, including sandbox and test values; inject them the same way as production secrets. | SEC-05, SEC-11 |
| D-09 | Log each error once, at its origin or at the point where it is translated. Callers do not log it again. Replaces "log only at the boundary". | GO-11, OBS-05, guide ch. 6 |
| D-11 | Business error contracts are project-specific: follow the contract the project profile names (status errors or in-body codes). Internal details never reach clients. | ARC-09, guide ch. 3, profile |
| D-13 | Superseded by D-20. | |
| D-19 | Errors are translated to catalog errors in the service layer. Handlers pass them through; the boundary maps catalog errors to transport codes. | GO-13, guide ch. 6 |
| D-20 | Handlers may call a single store method directly when no business logic is involved; anything with a rule, a transaction or several calls goes through a service. | ARC-08, guide ch. 3 |
| D-21 | Tooling: new services and new code use the tools this knowledge recommends (go-queryset, golang-migrate, GoMock, standard `testing`, integration tests in `tests/`); legacy services and changes to legacy code keep the tools and layout already in use. | guide ch. 1, 5, 9b, profile |
| D-22 | Tests prefer the standard `testing` package; Testify is allowed. | TST-10 |
| D-23 | Log identifiers and the necessary fields, never whole requests, responses or configuration. | OBS-04, SEC-10 |
| D-24 | Markdown is authoritative; the JSON pack is an offline export regenerated from it. Consumer pinning is not decided here (D-34). | README, ENGINEERING.md |
| D-25 | Knowledge is layered: engineering principles, language standards, reusable patterns (guides and references) and project profiles. Project stacks, tools and conventions live in profiles. | ENGINEERING.md, knowledge/profiles/ |
| D-26 | Code examples modified in the 2026-11-28 guide rewrite are owner-approved references; other examples and text are aligned with them. | guides, references |
| D-27 | Prefer code generation tools over handwritten implementations and follow existing project tooling. When modifying legacy code, follow its conventions and keep the change small; new code follows this knowledge and the project profile. | GEN-05, GEN-06 |
| D-28 | Autonomous engineering permissions: agents perform the listed read-only inspections and local, in-scope git operations without asking again; changes to shared or production environments need approval, except explicitly authorized QA testing with isolated data and accounts. The policy is knowledge-level; runtime enforcement is separate. | standards/autonomy |
| D-29 | Go coding conventions: group related variables in `var ()` blocks; flat `if` rather than `switch` for simple error handling; no fire-and-forget goroutines on request paths. | GO-06, GO-17, GO-18 |
| D-30 | Verification: race detection in the default test command; integration tests behind build tags; proactively run build, lint, unit, integration and (in local or authorized QA environments) E2E tests; skipped tests need a reason and an issue; all test directories are tracked; completion reports carry verification evidence; error codes are verified unique. | TST-04 to TST-06, TST-11 to TST-14, DEL-03 |
| D-31 | Database and messaging: no remote writes inside transactions; configurable pool limits; migrations validated against an empty database in CI with unique versions; prefer outbox, reconciliation and idempotency where appropriate; prefer shared consumer implementations; correct consumer lifecycle, retries and poison-message handling. | DB-06, DB-07, DB-10, DB-11, MSG-04, MSG-05, MSG-08 |
| D-32 | Security: no configuration dumps containing secrets; no credentials or personal data in source; no internal error details to clients; no global disabling of security lint checks; `govulncheck` and secret scanning in CI. | SEC-10 to SEC-12, DEL-06 |
| D-33 | Token optimization: bootstrap only entries for the agent's role and project languages (manifest `roles`, `languages`, `status`); load guides, references, skills and lessons on demand; replace duplicated text with rule-ID references; keep guide chapters near 6 KB. | manifest, scripts/export.py |
| D-56 | Existing code is active by default; only approved scoped legacy exceptions apply. Select the approved architecture, consolidate tests and use context-efficient discovery. | GEN-06, TST-15, TST-16, go-monolith |

## Approved by the owner (2026-11-29)

| ID | Decision | Implemented in |
| --- | --- | --- |
| D-01 | Approve all currently published knowledge entries and their existing rules and recommendations, preserving MUST/SHOULD/MAY strength and applicability. Unresolved research alternatives are not automatically selected. | manifest, knowledge, export |
| D-36 | Existing approved database conventions: internal auto-increment IDs by default, separate public Snowflake/UUID identifiers, username naming, UPPER_SNAKE_CASE enums and meaningful JSON column names. Preserve legacy contracts (D-27). | DB-15, DB-19–DB-21 |
| D-35 | Schema documentation is mandatory for new and changed tables, every column and explicit index. Comments state intent and give synthetic example values or query predicates. Every JSON column has at least one valid example value and key meanings. Use engine-native comments where available; otherwise versioned migration comments or schema documentation. | DB-23, guide ch. 5d |
| D-37 | Go struct literals: one field per line except readable simple inline literals of up to four fields with short names and values; prefer named local variables for complex function inputs. Apply legacy scope (D-27). | GO-19, GO-20, Go reference |

## Approved by the owner (2026-11-30)

| ID | Decision | Implemented in |
| --- | --- | --- |
| D-38 | Unit tests sit in the same folder as the code, one `{file}_test.go` per code file, neither merged nor split further. Needing many test files signals that the code file is too complex. Legacy code keeps its layout (D-27). | TST-15, guide ch. 1, 9 |
| D-39 | Integration, smoke and E2E tests live under `tests/`. | TST-16, guide ch. 1, 9b, profile |
| D-40 | Code and tests that check or validate the repository live under `tools/`. | ARC-11, guide ch. 1, profile |
| D-41 | The Go error catalog (error repository) is `pkg/erp`. Legacy services keep their package (D-27). | GO-21, guide ch. 1, 6, profile |
| D-42 | Versioned migrations live under `db/migrations/`, stated as a rule with an ID. Legacy services keep their directory (D-27). The migration tool stays as in D-21. | DB-24, guide ch. 1, profile |

## Approved by the owner (2026-12-02)

| ID | Decision | Implemented in |
| --- | --- | --- |
| D-45 | No record may stay open forever. At the reconciliation deadline an attempt without a final answer is failed, its owner reaches a terminal state, and the exhaustion is recorded as a durable event with an alert. A late confirmation still moves the record to its success state. Replaces "never treat deadline expiration as failure; preserve unresolved outcomes". | guide ch. 7b |
| D-46 | `logger.Error(nil, "message")` is allowed for a failure or anomaly that has no Go error; do not create `errors.New` only to carry the log message. | guide ch. 6 |
| D-47 | Flat orchestration: a branch is a named rule and one call, and the called method owns its writes and logging. Domain rules on entity state live in a `policy` package as named pure functions. Services are split by responsibility (rules, reconciliation loop, risk detection), not by caller. | guide ch. 4 |
| D-48 | State checks go through nil-safe methods on the entity, shaped like `IsProcessing`, not methods on the status type; inline status comparisons stay inside the models package. | guide ch. 5 |
| D-49 | Every non-terminal state has a way out: caller-supplied deadlines are capped by a configured maximum and overdue records are swept to a terminal state. Extends D-45. | guide ch. 5 |
| D-50 | Payment anomalies (late success on a closed record, duplicate payment, rejected result) are durable events written in the transaction that applies the result; correlation comes from the event history, not extra flags. | guide ch. 7b |
| D-51 | Tunable durations and limits live in configuration with a loader default, a `Validate()` check and the key in the shipped config files; constants keep fixed protocol and schema limits. | guide ch. 2 |
| D-52 | A call that returns only an error is checked as `if err := f(); err != nil`. | guide ch. 6 |
| D-53 | Self-explanatory code: comment only a non-obvious reason or constraint, never restate a name, keep doc comments short; name functions, types, files and packages by what they do. | guide README |
| D-54 | Agents present a plan and wait for approval before structural changes (new package or service, moved responsibilities, a choice between listed alternatives); small decided changes go ahead directly. | AUT-07 |
| D-55 | While the generated mocks a test needs are missing, keep pure-logic unit tests, leave dependency-mocked tests for later and report the gap; never hand-write the mocks instead. Clarifies D-03. | guide ch. 9b |

## Approved PR7 consistency amendments

| ID | Decision | Implemented in |
| --- | --- | --- |
| D-57 | Clarify precedence, approval scope, architecture selection, shared Go practices, test isolation, mock generation blockers and bounded reconciliation. D-56 supersedes implicit legacy exceptions in D-03, D-21, D-27, D-38, D-41 and D-42; D-57 scopes D-45, D-47, D-49, D-54 and D-55 as documented in current standards. Historical wording is retained for provenance, not as an independent exemption. | ENGINEERING.md, AUT-07, ARC-12, TST-08, TST-17, GO-22–GO-25, guides |

## Release decision (2026-11-28)
The owner approved publishing version 1.0.0 and merging PR #1, deferring the review findings to later enhancements. This approves the release baseline, not automatic promotion of every draft rule or resolution of D-01 through D-34.

## Open for owner review
Each item is a conflict between the reviewed repositories, between a repository and the industry baseline, or a preference that should not become a rule without approval.

| ID | Question | Options | Recommendation | Affects |
| --- | --- | --- | --- | --- |
| D-02 | Where may a shared persistence interface live? | consumer-side only (strict GO-03); allow a producer-side `Store` with `WithTransaction` composed of small interfaces | Allow the store exception; forbid producer-side interfaces for single-implementation services | GO-03 |
| D-04 | Migrations: forward-only or paired up/down? | forward-only plus restore plan; paired up/down | Forward-only with a written rollback plan for risky changes; down files are optional and rarely tested | DB-06 |
| D-05 | Keep size thresholds (about 6 dependencies, about 1000 lines)? | keep as review prompts; drop; enforce via lint (cyclop, funlen) | Keep as prompts only; enforce complexity via the existing lint where configured | GO-14 |
| D-06 | Commit message convention | conventional prefix; tracker ID prefix; both; free form | Tracker ID where the team uses one, imperative subject, body that states why. The current team format is recorded in the project profile, not as a general rule | DEL-05 |
| D-07 | Lint configuration lives in a shared CI template outside the repository | vendor a copy; add a documented local command; accept | Add a documented local command that runs the same linters and versions | DEL-04, GO-01 |
| D-10 | Database and TypeScript drafts | enrich now; defer | Database enriched in this pass; TypeScript deferred (no TypeScript in the reviewed services) | database, typescript |
| D-12 | Error code scheme: numeric domain ranges, or HTTP-like numbers plus a string key? | domain ranges; HTTP-like; keep per service | Keep per service; never mix in one service. Uniqueness checks are approved under D-30 | guide ch. 6 |
| D-14 | Per-user Redis mutexes serialize attempt start, submit and end without a database check | keep; add conditional updates or row locks behind them | Keep the mutex for contention, and add database-level guards on status writes | DB-09, guide ch. 8 |
| D-15 | The shared kit's gRPC client retries `NotFound`, `Aborted` and `Internal` (not `Unavailable`) for every method, sets no deadline, and skips certificate checks when TLS is on | change kit defaults; override per service; accept | Change the kit, which the kit owners must agree: retry only `Unavailable` and `ResourceExhausted` with jittered backoff, add a default deadline, verify certificates. Until then, services pass call options (guide ch. 11) | GO-15, SEC-06, DB-10 |
| D-16 | Answer streak counters that affect scoring live only in Redis and are incremented before the database commit | accept loss and document; increment after commit with a TTL; derive from persisted answers | Increment after commit with a TTL now; derive from persisted answers if scoring must be exact | guide ch. 8 |
| D-17 | Answer normalization differs by question type (gap fill: case, apostrophes and whitespace; unscramble: case only) | one shared normalization for all text answers; keep per type and document it | One shared function. Product decides whether punctuation and inner whitespace count, and each rule gets a test | guide ch. 4 |
| D-18 | A second importer for an old file format has no production caller but is still edited in parallel with the live importer | delete; keep | Delete it and its skipped tests; recover it from history if the format returns | ARC-10 |
| D-34 | Contract with Agentic Engineering: what the consumer pins (commit, tag, digest) and whether it may load `draft` entries | pinned commit plus digests; branch tip; release pack | Pin a commit or tag and verify per-entry digests; refuse draft entries unless the operator opts in | README, manifest |
| D-43 | Is a test that runs a service against a temporary embedded database (SQLite file) a unit test or an integration test? | unit, beside the code (hermetic); integration, under `tests/` | Unit: it needs no external infrastructure (TST-06); keep `tests/` for real transports, processes and shared infrastructure | TST-06, TST-15, TST-16, guide ch. 9b |
| D-44 | May repository checks run from `init()`, blank imports or application startup? | forbid; allow log-only checks | Forbid: run them as tests or CI commands that fail the build | ARC-05, ARC-11, GO-12 |

## Lessons
Promoted lessons are in knowledge/lessons/README.md. Candidates not yet promoted:
- L-01 A documented dependency rule without an automated check was violated (ARC-05).
- L-03 READMEs described commands and adapters that the binary did not contain (ARC-06).
- L-06 A cache keyed without the caller's entitlement serves one user's filtered view to others (guide ch. 4).
- L-07 Replace-style imports that delete before validating lose data when validation fails (guide ch. 5).
- L-08 A startup singleton that keeps per-request maps crashes the process under concurrent use (`concurrent map writes` cannot be recovered) and mixes users' data (GO-16).
- L-09 Dead parallel code is not free: every one of the last six changes to an unused importer had to be repeated in the live one (ARC-10).
- L-13 A dependency check moved from a test into `init()` behind a blank import read source files at startup: the built binary exited outside the source tree, and violations were only logged (ARC-05; D-44).
