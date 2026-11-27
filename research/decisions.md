# Unresolved decisions for owner review
Calibration date: 2026-11-28. Each item is a conflict between the reviewed repositories, between a repository and the industry baseline, or a preference that should not become a rule without approval. Evidence is kept in research/private/ (git-ignored).

| ID | Question | Options | Recommendation | Affects |
| --- | --- | --- | --- | --- |
| D-01 | Promote the calibrated drafts to approved? | approve all; approve per standard; keep draft | Approve per standard after reading the `cal: gap` rules, which change current practice the most | all standards |
| D-02 | Where may a shared persistence interface live? | consumer-side only (strict GO-03); allow a producer-side `Store` with `WithTransaction` composed of small interfaces | Allow the store exception; forbid producer-side interfaces for single-implementation services | GO-03 |
| D-03 | Test doubles: hand-written fakes or generated mocks? | fakes by default; mocks by default; both, by boundary width | Fakes for narrow consumer interfaces with semantics (locks, leases, copies); generated mocks only for wide stores | TST-08 |
| D-04 | Migrations: forward-only or paired up/down? | forward-only plus restore plan; paired up/down | Forward-only with a written rollback plan for risky changes; down files are optional and rarely tested | DB-06 |
| D-05 | Keep size thresholds (about 6 dependencies, about 1000 lines)? | keep as review prompts; drop; enforce via lint (cyclop, funlen) | Keep as prompts only; enforce complexity via the existing lint where configured | GO-14 |
| D-06 | Commit message convention | conventional prefix; tracker ID prefix; both; free form | Tracker ID where the team uses one, imperative subject, body that states why | DEL-05 |
| D-07 | Lint configuration lives in a shared CI template outside the repository | vendor a copy; add a documented local command; accept | Add a documented local command that runs the same linters and versions | DEL-04, GO-01 |
| D-08 | Strictness of SEC-05 for sandbox and test credentials | ban all literals in tracked config; allow public vendor-documented sandbox values with a comment | Ban all; inject sandbox values the same way as production ones | SEC-05 |
| D-09 | Log-and-return is widespread; how strictly to enforce GO-11? | blocker on new code; suggestion only | Blocker for new code; no mass rewrite of existing code | GO-11, OBS-05 |
| D-10 | Database and TypeScript drafts | enrich now; defer | Database enriched in this pass; TypeScript deferred (no TypeScript in the reviewed services) | database, typescript |

Candidate lessons (not promoted):
- L-01 A documented dependency rule without an automated check was violated (ARC-05).
- L-02 Skipping failing tests to unblock a release left at least eight skips without issues, including one in an authorization package (TST-05).
- L-03 READMEs described commands and adapters that the binary did not contain (ARC-06).
- L-04 Disabling TLS verification and committing credentials happened in one-line "chore" config commits; config changes need the same review as code (SEC-05, SEC-06).
