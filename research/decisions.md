# Unresolved decisions for owner review
Calibration date: 2026-11-28. Each item is a conflict between the reviewed repositories, between a repository and the industry baseline, or a preference that should not become a rule without approval. Evidence is kept in research/private/ (git-ignored).

| ID | Question | Options | Recommendation | Affects |
| --- | --- | --- | --- | --- |
| D-01 | Promote the calibrated drafts to approved? | approve all; approve per standard; keep draft | Approve per standard after reading the `cal: gap` rules, which change current practice the most | all standards |
| D-02 | Where may a shared persistence interface live? | consumer-side only (strict GO-03); allow a producer-side `Store` with `WithTransaction` composed of small interfaces | Allow the store exception; forbid producer-side interfaces for single-implementation services | GO-03 |
| D-03 | Test doubles: hand-written fakes or generated mocks? | fakes by default; mocks by default; both, by boundary width | Fakes by default. Second-pass evidence: a test file states that no mocking library is used, and the generated store mock has no users. Delete unused mocks | TST-08 |
| D-04 | Migrations: forward-only or paired up/down? | forward-only plus restore plan; paired up/down | Forward-only with a written rollback plan for risky changes; down files are optional and rarely tested | DB-06 |
| D-05 | Keep size thresholds (about 6 dependencies, about 1000 lines)? | keep as review prompts; drop; enforce via lint (cyclop, funlen) | Keep as prompts only; enforce complexity via the existing lint where configured | GO-14 |
| D-06 | Commit message convention | conventional prefix; tracker ID prefix; both; free form | Tracker ID where the team uses one, imperative subject, body that states why | DEL-05 |
| D-07 | Lint configuration lives in a shared CI template outside the repository | vendor a copy; add a documented local command; accept | Add a documented local command that runs the same linters and versions | DEL-04, GO-01 |
| D-08 | Strictness of SEC-05 for sandbox and test credentials | ban all literals in tracked config; allow public vendor-documented sandbox values with a comment | Ban all; inject sandbox values the same way as production ones | SEC-05 |
| D-09 | Log-and-return is widespread; how strictly to enforce GO-11? | blocker on new code; suggestion only | Blocker for new code; no mass rewrite of existing code | GO-11, OBS-05 |
| D-10 | Database and TypeScript drafts | enrich now; defer | Database enriched in this pass; TypeScript deferred (no TypeScript in the reviewed services) | database, typescript |
| D-11 | Handler error contract: errors returned as gRPC status, or error codes inside an HTTP 200 body? | status errors; in-body codes; keep both | Status errors for new handlers, which matches recently changed handlers. Migrate old handlers only with client owners, since this changes what clients see | guide ch. 3, GO-13 |
| D-12 | Error code scheme: numeric domain ranges, or HTTP-like numbers plus a string key? | domain ranges; HTTP-like; keep per service | Keep per service; never mix in one service; add a uniqueness test either way | guide ch. 6 |
| D-13 | May handlers call the store directly? | never; for read-only lookups; allowed | Never in new code; move logic when touching old handlers | ARC-08, guide ch. 3 |
| D-14 | Per-user Redis mutexes serialize attempt start, submit and end without a database check | keep; add conditional updates or row locks behind them | Keep the mutex for contention, and add database-level guards on status writes | DB-09, guide ch. 8 |
| D-15 | The shared kit's gRPC client retries `NotFound`, `Aborted` and `Internal` (not `Unavailable`) for every method, sets no deadline, and skips certificate checks when TLS is on | change kit defaults; override per service; accept | Change the kit, which the kit owners must agree: retry only `Unavailable` and `ResourceExhausted` with jittered backoff, add a default deadline, verify certificates. Until then, services pass call options (guide ch. 11) | GO-15, SEC-06, DB-10 |
| D-16 | Answer streak counters that affect scoring live only in Redis and are incremented before the database commit | accept loss and document; increment after commit with a TTL; derive from persisted answers | Increment after commit with a TTL now; derive from persisted answers if scoring must be exact | guide ch. 8 |
| D-17 | Answer normalization differs by question type (gap fill: case, apostrophes and whitespace; unscramble: case only) | one shared normalization for all text answers; keep per type and document it | One shared function. Product decides whether punctuation and inner whitespace count, and each rule gets a test | guide ch. 4 |
| D-18 | A second importer for an old file format has no production caller but is still edited in parallel with the live importer | delete; keep | Delete it and its skipped tests; recover it from history if the format returns | ARC-10 |

Candidate lessons (not promoted):
- L-01 A documented dependency rule without an automated check was violated (ARC-05).
- L-02 Skipping failing tests to unblock a release left at least eight skips without issues, including one in an authorization package (TST-05).
- L-03 READMEs described commands and adapters that the binary did not contain (ARC-06).
- L-04 Disabling TLS verification and committing credentials happened in one-line "chore" config commits; config changes need the same review as code (SEC-05, SEC-06).
- L-05 A remote write inside a database transaction, combined with a transport that retries `Internal`, can apply a side effect twice or leave it without a local record (DB-10, GO-15).
- L-06 A cache keyed without the caller's entitlement serves one user's filtered view to others (guide ch. 4).
- L-07 Replace-style imports that delete before validating lose data when validation fails (guide ch. 5).
- L-08 A startup singleton that keeps per-request maps crashes the process under concurrent use (`concurrent map writes` cannot be recovered) and mixes users' data (GO-16).
- L-09 Dead parallel code is not free: every one of the last six changes to an unused importer had to be repeated in the live one (ARC-10).
