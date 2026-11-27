# 10. Delivery

## Branches and commits (Keep; D-06)
- Branch names: `feat/<TICKET>-short-topic`, `fix/<TICKET>-...`, `chore/...`. Merge through a merge request.
- Commit subject: `[TICKET] type: imperative summary` (`[ABC-123] fix: compute submitted round per attempt status`). Use `[NO CARD]` only for genuinely untracked chores.
- A body for anything non-trivial: what was wrong or missing, why this approach, what it changes for callers. The best recent commits in the reviewed history do this; most older ones (`fix db`, `update`) do not.
- **Avoid** big-bang commits. A commit touching about 100 files and 9000 lines cannot be reviewed; split it into steps that each build and pass tests (DEL-01).
- Config is code: a one-line change that disables TLS verification or adds a credential gets the same review as a code change.

## Merge requests (Keep)
Use the template sections: Summary with the ticket, Changes, Notes (decisions and trade-offs), Database changes (none, migration, backfill), Evidence, Checklist. Fill them in:
- **Evidence**: the commands you ran and their results, plus request and response samples for API changes. "Tests pass" without a command is not evidence.
- **Database changes**: migration file names, the expand/backfill/contract step, backfill command with `--dry-run` output, rollback plan.
- **Backward compatibility**: proto field changes, event JSON changes, error-contract changes (chapter 3).

## CI and local checks (Adopt; D-07)
The shared CI template runs the linters, and its configuration is not in the repository. Until D-07 is decided, run this before pushing:
```sh
gofmt -l $(git ls-files '*.go' | grep -v '^vendor/')   # must print nothing
go vet ./...
golangci-lint run ./...                               # with the team's config when available
go test -race $(go list ./... | grep -v '/test$')
```
Do not silence a linter to pass CI (`//nolint`) without a comment saying why. Prefer fixing the cause, for example returning a concrete type instead of suppressing `ireturn`.

## Documentation (Adopt, ARC-06)
Update the README and `docs/ARCHITECTURE.md` in the same merge request when you change:
- a CLI command or flag (the README lists every command);
- a route or RPC audience;
- a package path, a module boundary or the owner of a table;
- how tests are run (build tags, scripts).

Drift found in this calibration: commands and providers documented but not built; a referenced design document that does not exist; package paths that moved; a statement that tests had no build tag after the tag was added. Reviewers run the commands the changed documents name.

## Rollout (Keep)
Order for a change with schema and code:
1. Migration (expand), deployed first.
2. Code that writes the new shape and still reads the old.
3. Backfill job: dry run, then real run, resumed with `--from-id` if interrupted.
4. Code that reads the new shape.
5. Contract migration, later.

Consumers and the server are separate processes from the same image: deploy them together when an event shape changes, and keep decoders tolerant of both shapes during the rollout.

## Review checklist
Use the backend risk pass in `knowledge/skills/code-review/SKILL.md`. The most frequent findings in these services were:
1. internal error text in responses;
2. log-and-return;
3. business logic and store access in handlers;
4. status writes that bypass the transition table;
5. per-message `context.Background()` and unjoined goroutines;
6. messages dropped with only a log;
7. secrets and insecure flags in tracked config;
8. skipped tests without tickets;
9. documentation drift.
