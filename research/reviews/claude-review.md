# Independent review: engineering-knowledge v0.3.0 draft (sanitized)

Reviewer: Claude (Opus 5.5), independent and read-only. Date: 2026-11-28.
Confidential evidence (repository names, pinned revisions, file paths, line references) is in `research/private/claude-review-evidence.md`, which is git-ignored. This report uses aliases and contains no production code, credentials or identifiers. Nothing was implemented; every change below waits for owner approval.

## 1. Verdict
The industry baseline and most standards are sound, and several production patterns deserve to become team defaults. The draft is **not ready to promote**, for three reasons:

1. **The staged rewrite of the Go guide contradicts the standards and settles open owner decisions without approval.** The clearest case: the committed guide said hand-written fakes are the convention (TST-08, D-03), and the staged guide forbids them. It also mandates tools that the largest reviewed service does not use.
2. **The error-logging and handler rules conflict with the owner's own written preferences.** GO-11, ARC-08 and D-09/D-13, as worded, would block the logging and handler style the owner asks agents to follow.
3. **Validation fails and the consumer is unpinned.** `export.py --check` fails, and the only consumer follows this branch's tip without pinning a commit or digest, so unreviewed text would reach agents.

## 2. Scope, coverage and duration
| Item | Value |
| --- | --- |
| Knowledge repository | branch `calibrate/go-backend-2026-11` at the latest commit plus a staged, uncommitted rewrite of 14 files (+1,773/−796 lines): the guide README, chapters 1–11 and the Go reference |
| Knowledge files read | all 39 tracked files, about 3,500 lines: every standard, role, skill, guide chapter, reference, research note, the manifest, schema, export script and tests, plus the CI workflow and the staged diff |
| Production repositories | 3 Go services under explicit owner authorization. Service A is a payment gateway. Service B is a content and aggregation service. Service C is a messaging and forum service, new since the prior calibration |
| Pinned revisions | A: `main`, 23 commits. B: `main`, 1,002 commits. C: a fix branch one commit ahead of `main`, 849 commits. Full hashes are in the private evidence |
| Production code in scope | A 56 files / 4,581 lines; B 271 / 40,812; C 150 / 19,563 (tracked, non-generated, non-vendor, non-mock), plus 75 test files (13,775 lines) |
| Read in full or near full | about 4,000 production lines: entry points, wiring, config, store and transaction code, the payment state machine, callback and consumer paths, error interceptors, one service per domain sample, websocket hub, goroutine sites, team spec documents. Also the shared kit's gRPC client and Kafka consumer, and the consumer loader in the agentic-engineering repository |
| Covered by measurement only | the rest of B and C, by pattern counts across all tracked files (context use, goroutines, logging, wrapping, transactions, locks, skips, mocks, persistence style) and targeted greps |
| Not reviewed | generated code, vendored libraries other than the shared gRPC client and Kafka consumer, protobuf contracts, production behaviour, dashboards, incidents, the shared CI template |
| Wall-clock duration | 09:33:11 to 09:47:10 UTC on 2026-11-28, about 14 minutes. This is measured from session timestamps, not estimated; most of it was automated tool runs, so close reading was limited to the parts listed above |

## 3. Cross-repository comparison
Each row gives what each service does, then the knowledge base's current position and this review's verdict.

| Practice | A (payment) | B (content) | C (forum) | Knowledge base now | Verdict |
| --- | --- | --- | --- | --- | --- |
| Error translation point | service and interceptor | handler (team spec: services return raw errors) | service (maps store errors to a catalog error) | GO-13 boundary; guide: services translate | **Decide** (D-19) |
| Error logging | log at origin; interceptor logs non-catalog errors again | log at every layer (one reward failure logged three times) | log once where the store error is translated; callers do not re-log | GO-11 "log at boundary, never log and return" | **Decide**: reword GO-11 (§6) |
| Business errors to clients | status errors | HTTP 200 with the code in the body, nil error (documented team contract); 140 responses embed internal error text | status errors (catalog) | D-11 recommends status errors | **Decide**: D-11 conflicts with B's written spec |
| Handlers calling the store | 0 sites | 151 | 158 | ARC-08 and D-13: never | **Decide**: conflicts with owner preference |
| Interfaces | producer-side `Service` plus `nolint:ireturn` | producer-side store, generic repository | producer-side services | GO-03 consumer-side; REFERENCE lists the producer-side form as "Avoid" | **Decide** (D-02 is broader than stores) |
| Persistence | go-queryset | shared generic repository with typed filters and updaters | go-queryset | staged guide: "use go-queryset", "no generic filters or updaters" | **Avoid** the mandate; make it a project profile |
| Transactions and locks | intent → remote call → outcome; row locks; SKIP LOCKED plus lease | locks and transactions, but a remote reward write inside a transaction | 1 transaction in the codebase | DB-02 to DB-05, DB-10 | **Keep** A's pattern; B violates DB-10 |
| Test doubles | no tracked tests | hand-written fakes; generated store mock has no users | mockery with testify | committed: fakes; staged: GoMock only, fakes banned | **Decide** (reopen D-03) |
| Integration tests | in git-ignored directories | infrastructure tests untagged, run by default `go test ./...` | build-tagged | TST-06; committed guide called B's tagging "Keep" | **Adopt** tagging; correct the calibration claim |
| Skipped tests | — | 7 | 17, none with an issue, one an authorization test | TST-05 | **Keep** TST-05 as a blocker |
| Goroutine lifetime | none in service code | consumer `Close` is a no-op | same consumer copied; fire-and-forget goroutines in handlers; 48 `context.Background()` calls | GO-05, GO-06 | **Keep** the rules; fix the consumer once in the kit |
| Lint in repository | none | none | strict config, but 546 open findings and the TLS check excluded globally | DEL-04, GO-01 | **Adopt**, with a gate |
| Credentials in tracked config | sandbox provider values | four literal values plus a TLS-skip flag | none in config; secrets printed to stdout outside production | SEC-05, SEC-06 | **Keep** as blockers; add SEC-10 (§7) |
| Migrations | 1 forward file | paired up/down for some files | 7 files share one version; one file has no direction suffix | DB-06, D-04 | **Adopt** a CI check that applies migrations to an empty database |
| Agent specs in repository | none | about 1,900 lines of filled team specs | unfilled templates | — | **Decide** how project specs relate to this pack (D-25) |

## 4. Findings by severity
"Knowledge" findings are defects in this repository. "Production" findings are evidence that a rule is needed or must be worded differently. They are not requests to change those services from here.

### Critical
**K1. The staged guide rewrite contradicts the standards and settles undecided questions.**
- Test doubles. The README "Testing and Delivery" section and chapter 9 "Test Doubles" say never to write fakes and to prefer GoMock. TST-08 and the D-03 recommendation both say fakes by default. Service B's practice is fakes, Service C uses mockery, and none uses GoMock.
- Commit and branch format. Chapter 10 mandates a `[TICKET] type:` subject and ticketed branch names while D-06 is still open.
- Persistence. Chapters 1, 4 and 5 mandate go-queryset and ban generic filters or updaters. That forbids the core persistence pattern of the largest service.
- Handlers. Chapter 3 says "Never access stores", which settles D-13.
- Error contract. Chapter 3 forbids "failure codes with a nil error in new handlers", which settles D-11 against Service B's documented contract.
- Lost markers. The rewrite drops the Keep/Adopt/Avoid/Decide tags, the "draft, owner approval pending" status line and the "all code is synthetic" statement. Readers can no longer tell evidence from preference.
- Lost evidence. It removes the Avoid examples that came from real defects, such as answering before authorizing, and the counts of internal error text in responses.

*Impact:* agents loading chapter 9 would reject the only test-double style the main service uses, and would treat unapproved preferences as MUST rules. *Fix:* if the rewrite reflects owner intent, record each settled point as an approved decision and update TST-08, DEL-05 and ARC-08 in the same change. Otherwise restore the committed positions and keep the rewrite's genuine improvements (§7, R1).

**K2. The error-logging policy is contradictory in four places.**
- GO-11 says "return wrapped, or log and degrade, not both; unexpected errors are logged once at the boundary".
- The guide README says "never log and return the same error".
- The chapter 4 caching example and the chapter 6 handled-failure example log and then return.
- The owner's standing preference is that each service function logs the errors it produces (store calls, external calls, parsing), and callers of that service do not log again.

Service C follows the owner's preference exactly. Service B logs at every layer, and Service A logs at origin and again in the interceptor. D-09 recommends making GO-11 a blocker for new code, which would block the owner's own convention. *Fix:* reword GO-11 as in §6, and note that the interceptor logs only errors nobody logged yet (§7, R2).

**K3. The handler rule conflicts with an owner preference.** The owner asks that a service method which only wraps one store call not exist; the handler calls the store directly. ARC-08, D-13 and chapter 3 forbid handlers from touching stores. The two can coexist, for example: "handlers may call one store method directly for a single read or write with no business rule; anything with a rule, a transaction or more than one call goes through a service." That needs an owner decision (D-20).

### High
**K4. Validation fails.** `export.py --check` exits 1 because `dist/knowledge-pack.json` is stale against the staged guides, and `test_committed_pack_is_current` fails for the same reason. All other checks pass. CI would fail on this branch.

**K5. The prior calibration's evidence is missing, and one of its claims is wrong.**
- `research/private/` did not exist in this checkout, so no pinned revisions or denylist were available. The confidentiality check therefore ran with generic patterns only.
- The committed guide labelled "integration tests in `test/` with a build tag on every file plus `doc.go`" as an established Keep convention. Service B's integration directory has no build tags and no `doc.go`, and was last changed two months before the calibration. Several of its tests connect to a shared database when someone runs `go test ./...`.
- "Service A has no tests" is true for tracked code, but 11 test files exist locally in directories that `.gitignore` excludes. They are invisible to review and CI.

*Fix:* restore the private evidence, or record that it is lost. Re-check every "Keep" and `cal: established` label against pinned revisions before promotion.

**K6. The integration is unpinned, and its contract is undocumented.** The agentic-engineering loader reads `manifest.json` and the Markdown files directly. It does not read the dist pack, does not check `sha256`, and does not enforce `status: draft`. It accepts this calibration branch by name and syncs it by fetch plus hard reset to the branch tip. Meanwhile this README still says the import "is not implemented yet". The manifest, not the pack, is the real contract, and any push to this branch changes what agents load without review. *Fix:* see R6.

**K7. Production defects the standards miss or under-weight.**
- Service C prints its full configuration to stdout in every non-production environment, and a dump command prints it everywhere. Two password fields are serialized: one has no JSON tag and one is tagged. SEC-04 and OBS-04 do not name configuration dumps.
- Service C's lint configuration excludes the gosec "TLS verification disabled" check (G402) for the whole codebase and disables `nolintlint`. That conflicts with SEC-06 and with chapter 10's rule that every suppression needs a reason.
- The shared kit's gRPC client still retries `NotFound`, `Aborted` and `Internal` for every method, has no default deadline, and skips certificate checks when TLS is on (D-15). This holds in the newest kit version reviewed, which is newer than the one D-15 was raised against.
- The kit's Kafka consumer is careful in two ways: it uses the session context and commits only contiguous offsets. But it skips undecodable records with a log line, retries at a fixed interval without jitter, loops on a poison record after the retry limit, and does not join its goroutine in `Close`. Services B and C carry an identical copied event consumer whose `Close` does nothing.
- Service B still makes a remote reward write inside a database transaction without an idempotency key, which is the L-05 pattern. Its handlers ignore errors from reward consumption and lock release.
- Service B's latest commit changed authorization behaviour and left the permission-matrix test failing on `main`. Two more test packages fail on `main` as well. This shows the TST-04 and TST-05 risk in practice.
- Service C keeps about 24,000 user and class identifiers as CSV files in the source tree for campaign sends, which is personal data in version control.
- Service C's Makefile `migrate` target calls a command that does not exist (L-03 again). Seven of its migrations share one version number. By golang-migrate's parsing rules this would be rejected; this was inferred, not executed.

### Medium
**K8. Some guide examples break the guide's own rules.**
- The chapter 9 GoMock example asserts on the mock itself, which its own next bullet forbids.
- Chapter 4 calls `errors.Is(redis.Nil, err)` with the arguments reversed, checks `err != nil` redundantly after `if err == nil` returns, and logs and returns.
- The chapter 5 `go:generate` line names the wrong input file.
- Chapter 1 says `tests/` while chapter 9 says `test/`.
- The chapter 3 example logs a routine Info line, which chapter 6 says to avoid.
- Chapter 4 validates with `switch`, where the owner prefers plain `if` for error handling.

Agents copy examples more faithfully than prose.

**K9. Project conventions are presented as universal rules.** The guide names one team's stack and helpers as rules: go-queryset, golang-migrate, GoMock, the shared kit's connection factory, a specific logging helper, `reader.With`, and `internal/constant/cache.go`. That makes the pack unportable and wrong for Service B. Section 6 shows which layer each belongs in.

**K10. Some rules are flatly contradicted by a team's written spec.** Service B's team spec documents logging the whole request and a "Start" line on every RPC (51 and 18 sites), against OBS-04. It also documents in-body business errors, against the D-11 recommendation. Either the owner approves an exception or the team spec changes; the knowledge base should not silently override a written team contract.

**K11. Duplication and token cost.**
- The guide is 78 KB, about 19.5k tokens, loaded by whole chapter.
- The README's "Core Engineering Rules" restate the standards without rule IDs, so they drift independently.
- Expand/backfill/contract appears in chapters 5 and 10. Verification commands appear in chapters 1, 9 and 10. The backend-data reference overlaps chapters 5 and 7.
- Chapter 9 alone is 10 KB.

**K12. Role-based loading is not expressible.** All 4 roles and all 11 standards are `bootstrap`: 19,673 bytes, about 4.9k tokens, 82% of the budget. That includes the empty TypeScript placeholder and the messaging and database standards for every agent, whatever its role or language. The manifest has no field for role, language, applicability or per-entry status.

**K13. Validator gaps.**
- No denylist exists, so the confidentiality scan is generic-only.
- `.github/` is not scanned.
- `load` is optional in the schema but required by the script.
- Nothing stops a guide from settling an open `Decide` item.
- The TypeScript draft cites an unregistered source in prose, which the checker cannot see because it validates rule lines only.
- `research/CLAUDE_TASK.md` still tells agents to exclude employer repositories, while the calibration and this review used them under authorization.

### Low
**K14.** The `debugging` and `technical-design` skills, the `lead` role and the lessons index are one-line stubs. The candidate lessons L-01 to L-09 are good material but live only in `decisions.md`.

**K15. Minor code-level observations for the reference.**
- Transaction errors are wrapped twice with the same prefix (A and B).
- `logger.Error` is called with a nil error (A once, B 9 times).
- Context cancellation is reported as an internal error and logged as unhandled (A).
- Connection pool limits are hard-coded in two services (DB-07).

## 5. Practice register
**Keep.** Proven in production and correctly captured:
- intent → call → outcome with scheduled reconciliation (A; DB-10, MSG-06);
- transactional outbox through CDC (A; MSG-02);
- transition tables with validation after the row lock, parent before children (A, B; DB-03);
- `SKIP LOCKED` with a lease (A; DB-04);
- recovery as the outermost interceptor, plus one translation point (A; GO-13);
- `Validate()` refusing insecure flags outside development (A; SEC-06);
- `MaxBytesReader` on callbacks and redirects only to stored URLs (A; SEC-07, SEC-08, SEC-09);
- session-context consumers with contiguous offset commits (kit);
- `run() error` with one exit (A, C);
- a method-scoped logger derived once from context (all three; owner preference);
- pure-function decisions with table tests (B);
- `--dry-run` defaulting to true for jobs (C).

**Adopt.** Missing or under-specified:
- a per-service lint config plus one local command, gated in CI (DEL-04);
- `-race` in the default test target;
- `govulncheck` in CI, as the official Go vulnerability workflow recommends;
- secret scanning before merge (SEC-05 names it, but no service runs it);
- a uniqueness test for the error-code catalog (B already has a duplicate);
- applying migrations to an empty database in CI;
- tracking every test directory in version control;
- a rule against printing configuration (proposed SEC-10);
- pool limits from configuration (DB-07);
- one fixed consumer in the shared kit instead of copies.

**Avoid:**
- internal error text in responses (B);
- remote writes inside transactions (B);
- `context.Background()` or fire-and-forget goroutines on request paths (C);
- global lint exclusions for security checks (C);
- credentials in tracked config, including sandbox values (A, B);
- personal-data lists in source (C);
- KB-wide mandates for one mocking, query or migration tool;
- "never" rules for project tools.

**Decide.** See §8.

## 6. Recommended layering
Distinguishing the four layers fixes K1, K3, K9 and K10 without losing content.

| Layer | Holds | Load | Example |
| --- | --- | --- | --- |
| Engineering principles | language-free rules | bootstrap | atomic writes for state that matters; verify before claiming |
| Language standards | Go idioms backed by official or widely adopted guides | bootstrap for Go roles only | GO-03, GO-05, GO-06 |
| Reusable patterns | mechanisms with trade-offs, stack-neutral | on demand | outbox, intent-then-call, lock-then-validate, fakes versus mocks |
| Project profile | the team's stack and conventions: tools, paths, helpers, commit format, error envelope | on demand, per project | go-queryset or the generic repository, mockery or fakes, the logging helper, a ticketed commit format |

**Proposed GO-11 wording (for D-09):** "MUST log each error once. Log it where its detail is lost: at the call that produced it when you translate it to a catalog error, or at the boundary when it travels up unchanged. Code that receives an error that was already logged returns or maps it without logging. The boundary interceptor logs only errors that are not catalog errors and were not logged." This keeps Uber's "handle errors once" and Google's "avoid duplicate logging", and matches the owner's preference and Service C's code.

## 7. Recommended changes, in order
Each change comes with its rationale and trade-off. None has been made.

1. **R1. Reconcile the staged guide with the standards before committing it.** Keep its real improvements: the consumer and reconciliation rules, the HTTP client and archive rules, and the temporary-file lifecycle. Restore the Keep/Adopt/Avoid/Decide tags and the status line. Remove or flag every line that settles D-03, D-06, D-11 or D-13, or move it to a project profile. Fix the K8 examples. *Trade-off:* a smaller guide, and some of the rewrite's tool advice becomes optional.
2. **R2. Reword GO-11, OBS-05 and the guide's logging lines (§6), then re-decide D-09.** *Trade-off:* the rule becomes "log once at the point detail is lost" instead of "log only at the boundary". That is slightly harder to lint, but it matches how the team works.
3. **R3. Settle the handler and store question (D-20) and the test-double question (D-03 reopened), then align ARC-08, TST-08 and chapters 3 and 9.**
4. **R4. Regenerate and validate the pack** after R1 to R3 are approved. Add a private denylist with the real repository and host names, and scan `.github/`.
5. **R5. Introduce role and language applicability in the manifest.** Add optional `roles`, `languages` and `status` fields, and a third load class (for example `role`) so a reviewer agent does not bootstrap TypeScript or architect text. Move the TypeScript placeholder to on-demand until it has rules. *Trade-off:* this is a schema change (bump `schemaVersion`), and the consumer must learn the field.
6. **R6. Make the consumer contract explicit.** State that the manifest plus Markdown is the contract and that the pack is an offline export, or the reverse, and keep the README accurate. Have the consumer pin a commit or tag, verify per-entry digests, and refuse or label `draft` content unless the operator opts in. *Trade-off:* updates need a deliberate bump.
7. **R7. Split the guide into a portable pattern guide and a project profile (§6).** Deduplicate the README core rules into rule-ID references. Keep chapters under about 6 KB, or split them by section with stable anchors so loaders can fetch sections. *Trade-off:* more files, and links must stay valid (add a link check).
8. **R8. Add the missing rules from the evidence:**
   - SEC-10: never print or dump configuration containing secret fields; serialize secrets as redacted.
   - TST-10: every test directory is tracked.
   - DEL-06: run govulncheck and a secret scanner in CI.
   - DB-11: migrations must apply cleanly to an empty database in CI, with unique versions.
   - MSG-04 nuance: a CDC trigger consumer whose source of truth is the database, with reconciliation behind it, may skip an undecodable record, but only with an alert on the skip rate.
9. **R9. Re-validate the calibration labels** (`cal:` markers and Keep tags) against pinned revisions, and record the revisions privately. Update `research/CLAUDE_TASK.md` to reflect the authorization actually given.
10. **R10. Promote L-01 to L-09** to `knowledge/lessons/` once approved, and add the new candidates from this review: an authorization hotfix without its test update; copied consumer code with a no-op `Close`; secrets in a non-production config dump.

## 8. Decisions requiring owner approval
| ID | Question | Options | Recommendation |
| --- | --- | --- | --- |
| D-03 (reopen) | Test doubles | fakes by default; generated mocks by default (mockery or GoMock); per-project profile | Fakes by default for semantic boundaries (locks, stores with expiry or copy semantics); generated mocks allowed for wide external clients. The tool choice goes in the project profile; never ban either |
| D-09 (reword) | Logging policy | boundary-only (current GO-11); log at the point of translation (owner preference); hybrid | The §6 wording; blocker for new code, no mass rewrite |
| D-11 (revisit) | In-body business errors versus status errors | as recommended; keep Service B's documented contract as an approved exception; migrate with clients | Approve B's contract as a per-service exception. Require "no internal text in any response" everywhere, which is the part that is actually a defect |
| D-19 (new) | Where errors are translated to catalog codes | service; handler; interceptor only | Service, at the call that loses detail, which matches the owner preference and Service C. The handler only passes errors through |
| D-20 (new) | Handlers calling a store directly | never; single call with no rule; allowed | Single call with no business rule (the owner preference); anything else goes through a service |
| D-21 (new) | Persistence tooling | go-queryset; shared generic repository; per project | Per project profile; no KB-wide mandate |
| D-22 (new) | Assertion library (testify) | allowed; standard library only | Standard library by default (Google style discourages assertion libraries); allow where a project already uses one, without mixing styles in one package |
| D-23 (new) | Logging requests and RPC "Start" lines (Service B's spec) | approve; forbid; identifiers only | Identifiers only (OBS-04); change B's spec when touched |
| D-24 (new) | Contract with Agentic Engineering | manifest plus Markdown at a pinned commit; dist pack with digests; both | A pinned commit plus per-entry digests; the dist pack becomes a release artifact, not a committed file |
| D-25 (new) | Relation to per-repository agent specs (Service B has about 1,900 lines; Service C has empty templates) | this pack generates project specs; project specs override the pack; independent | The pack supplies principles, standards and patterns; each repository's spec is its project profile and links to rule IDs |
| D-26 (new) | Status of the staged guide rewrite | owner-authored policy; agent draft to reconcile | Needs the owner's statement; it decides whether R1 restores or ratifies |

## 9. Validation results
| Check | Result |
| --- | --- |
| `python3 scripts/export.py --check` | **fail**, exit 1: `dist/knowledge-pack.json is stale`. Warning: no private denylist, so generic patterns only. All other validations (manifest, schema, orphans, fences, rule IDs, citations, decision references, bootstrap budget, secret patterns) passed |
| `python3 -m unittest discover -s scripts -p 'test_*.py'` | 17 tests, **1 failure** (`test_committed_pack_is_current`, same cause) |
| Bootstrap budget | 19,673 of 24,000 bytes; no single entry over the 3,500-byte warning, though the Go standard is 3,462 bytes |
| Service A | gofmt clean; build and vet pass; race tests pass, but there are no tracked tests (0% coverage); lint: 1 issue, in an untracked directory |
| Service B | gofmt clean; build and vet pass; race tests (51 packages, with the database-writing integration package and the importer excluded): **3 packages fail on `main`** (authorization matrix, session resolution, SQL shape); lint, default linters: 23 issues, 14 of them errcheck |
| Service C | gofmt clean; build and vet pass; race tests (32 packages, tagged integration excluded): pass; most service packages have 0% coverage; lint under its own config: **546 issues** (228 in non-test code) |
| Not run | integration tests (they write to shared databases); `govulncheck` and a secret scanner (not installed); the shared CI template (not available) |

The tooling was Go 1.25.5 and golangci-lint 1.64.8. The services pin Go 1.24 in `go.mod`, so results under their pinned toolchain could differ slightly. Linker warnings seen during the runs come from the local macOS toolchain, not from the code.

## 10. Limitations and remaining blockers
- Three services from one organization are a small sample. How often a pattern appears is not evidence of approval.
- I read about 4,000 production lines closely; everything else is covered by measurement only. Severity in B and C relies partly on counts.
- Prior calibration evidence was not available, so I could not re-check its per-file claims. Section 4 reports the ones I could.
- I did not run migrations; the duplicate-version finding is inferred from golang-migrate's documented parsing.
- During the review, a redaction command (BSD sed has no `\s`) displayed one service's tracked sandbox provider credentials in the session output. They are not written to this report or the private evidence. Treat them as exposed: SEC-05 already says to rotate committed credentials.
- I did not re-fetch external sources in `research/sources.md`. The new references in §5 and §8 (govulncheck, Google style on assertion libraries) are well-established guidance, but they need to be registered with exact sections before rules cite them.
- **Blockers to promotion:** K1 to K4 (contradictions and failing validation), K6 (unpinned consumer) and owner decisions D-03, D-09, D-11, D-19, D-20 and D-26.
