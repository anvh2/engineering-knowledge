---
name: debugging
title: Debugging skill
description: Find and fix the root cause of a defect or incident with evidence, a regression test and a verified fix, using read-only inspection by default.
group: quality
capabilities: quality
---
Work in this order and keep notes of each observation with its source (command, log query, file and line).

1. **State the symptom precisely.** Expected versus actual behaviour, first and last occurrence, affected inputs, users or messages, and the environment. Name what is not affected.
2. **Gather evidence read-only (AUT-01).** Start with the manifest, current diff and named paths. Use `rg -n` / `rg --files`, falling back to `git grep` / `git ls-files` or native search. Use ast-grep for structural matches or Serena/LSP for symbols and references if available. Read bounded ranges, callers, contracts and tests; expand only when a hypothesis needs evidence. Check indexed results against the current worktree, revision and dirty changes; fall back to direct reads when stale. For a retry bug, locate the retry function, callers and failing test before exploring adjacent layers. No default full repository scan. Logs, metrics and traces for the window; Kubernetes `get`, `describe`, `logs`, `top`, `rollout status`; recent deploys, config changes and Git history of the touched paths; CI logs; database schema, indexes and query plans through read-only credentials; cache and queue metadata. Record identifiers, never secrets or personal data (AUT-05). Ask before any write to a shared environment (AUT-03).
3. **Reproduce.** Prefer a failing unit or integration test; otherwise a local or authorized QA reproduction with isolated test data. If it cannot be reproduced, say so and continue from evidence.
4. **Isolate.** Narrow by layer (handler, service, store, external call, consumer), by change (`git log`, `git bisect` on a local branch) and by input. Check the usual suspects: errors logged and dropped, context replaced by `context.Background()`, goroutines without owners, remote calls inside transactions, cache keys missing an input, non-idempotent retries, poison messages, lock ordering (GO-05, GO-06, DB-10, MSG-04).
5. **Form and test hypotheses one at a time.** Predict what each would show, then check it. Discard hypotheses the evidence contradicts; do not change code to "see if it helps".
6. **Fix the root cause.** Keep the change to the defect's scope and follow the code's existing conventions (GEN-06). If the defect class can recur elsewhere, list the other sites instead of fixing them silently.
7. **Add regression coverage.** A test that fails before the fix and passes after (TST-01, TST-02); for data defects, an idempotent `--dry-run` repair job and its dry-run output.
8. **Verify.** Run build, lint, race tests and the affected integration or E2E tests (TST-11, TST-12). For incidents, confirm recovery in metrics or logs after deployment.
9. **Report.** Symptom, root cause with evidence, fix, tests and their results, data repair status, remaining risks, environments inspected (TST-04, AUT-06). Propose a lesson if the cause is reusable (knowledge/lessons/).
