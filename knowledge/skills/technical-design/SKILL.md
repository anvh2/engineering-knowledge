---
name: technical-design
title: Technical design skill
description: Produce a reviewable technical design that states constraints, compares alternatives, decides, and names data ownership, failure behaviour, rollout and verification.
group: architecture
capabilities: architecture
---
Write the design before implementing anything non-trivial. Keep it as short as the decision allows.

1. **Context and goal.** The problem, who is affected, what success looks like, and explicit non-goals.
2. **Constraints.** Existing system boundaries and conventions (ARC-01, GEN-06), the project profile's stack and tools (D-25), compatibility with current clients and event consumers, data volume, latency and cost limits, and security requirements.
3. **Current state.** How the system works today, from code and read-only inspection (AUT-01): the modules, tables, messages and external calls involved.
4. **Alternatives.** At least the simplest viable option and the preferred one; for each, effort, risks, operational cost and what it rules out. Prefer the simplest adequate option; justify extra complexity (ARC-02).
5. **Decision.** The chosen option and why, recorded as an ADR when it is consequential (ARC-04).
6. **Data and state.** For every important state: the single writer, transitions and transition table, transaction boundary, lock order, idempotency key with its unique constraint, outbox events, and the reconciliation path (ARC-07, DB-02, DB-03, DB-05, MSG-02, MSG-06). No remote writes inside transactions (DB-10).
7. **Interfaces.** API and event contract changes, the business error contract (ARC-09), backward compatibility and versioning.
8. **Failure behaviour.** Timeouts, retries and their codes, partial failure, ambiguous outcomes, poison messages, cache and lock failure, and what an operator sees (GO-15, MSG-04, OBS-01).
9. **Security.** Authorization model and object ownership, secrets handling, personal data, untrusted input (SEC-02, SEC-05, SEC-09, SEC-11).
10. **Rollout.** Document changed tables, columns, and indexes with synthetic examples (JSON samples for JSON columns; DB-23). Migrations (unique versions, empty-database validation), expand, backfill, contract order, feature flags, deployment order of server, consumers and jobs, rollback or forward recovery (DB-11, guide ch. 10).
11. **Verification.** Tests by level (unit, integration, E2E), the checks that prove each risk is handled, and the metrics to watch after release (TST-07, TST-11).
12. **Open questions.** What needs an owner decision, with options and a recommendation.

Review the design with the architect or reviewer role before implementation; update it when the implementation diverges.
