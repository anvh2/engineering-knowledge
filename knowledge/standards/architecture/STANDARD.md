---
title: Architecture standard
description: Rules for system boundaries, checked dependency rules, accurate documentation, single writers, thin handlers, error contracts and repository checks.
group: architecture
capabilities: architecture
---
# Architecture standard
Status: approved; calibrated 2026-11-28; owner approval D-01.

- ARC-01 SHOULD evaluate design in the context of the existing system before introducing new modules or services. [G3]
- ARC-02 SHOULD defer speculative extensibility until a concrete requirement exists. [G3] (cal: mixed)
- ARC-03 SHOULD make responsibilities, ownership and dependency boundaries clear. [Local approved policy D-01] (cal: established)
- ARC-04 MUST document consequential tradeoffs, migration risks and failure behavior. [Local approved policy D-01] (cal: established)
- ARC-05 SHOULD enforce documented dependency rules mechanically (an import test, layout validator or lint rule); an unchecked rule drifts. [Local approved policy D-01] (cal: gap)
- ARC-06 MUST keep README and architecture documents consistent with the commands, routes, packages and files they name, in the same change. [Local approved policy D-01] (cal: gap)
- ARC-07 SHOULD give each persisted aggregate a single writer and explicit state transitions owned by the domain model; MUST enforce a declared transition table on every status write. [Local approved policy D-01] (cal: mixed)
- ARC-08 SHOULD keep transport handlers thin: decode, authorize, call one service method, encode. A handler MAY call a single store method directly when no business logic is involved; business rules, transactions, several store calls and worker pools live in services. [Local approved policy D-20] (cal: mixed)
- ARC-09 MUST follow the project's business error contract (status errors or in-body codes, named in the project profile) and MUST NOT put internal error text, SQL or upstream messages in any response. [Local approved policy D-11, D-32] (cal: gap)
- ARC-10 SHOULD delete dead code and parallel implementations; one implementation per behaviour, with only the format-specific parsing separate. [Local approved policy D-01] (cal: gap)
- ARC-11 MUST keep code and tests that check or validate the repository itself, such as dependency-rule, layout or generated-file checks, under `tools/` (retain the existing location only with an approved scoped exception, GEN-06). [Local approved policy D-40]

Verification: justify the boundary against the simplest viable alternative; run every command a changed document names; no network services solely to organize code.

- ARC-12 SHOULD keep orchestration readable and flat; simple conditions may remain inline. Extract named rules or cohesive policy packages only for meaningful complexity, responsibility or reuse. Entity state checks belong to entity methods and transitions to domain models. [Local approved policy D-47, D-48, D-57]
