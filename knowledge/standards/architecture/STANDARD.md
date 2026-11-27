# Architecture standard
Status: draft; calibrated against two production Go services (2026-11-28); owner approval pending.

- ARC-01 SHOULD evaluate design in the context of the existing system before introducing new modules or services. [G3]
- ARC-02 SHOULD defer speculative extensibility until a concrete requirement exists. [G3] (cal: mixed)
- ARC-03 SHOULD make responsibilities, ownership and dependency boundaries clear. [Local proposed policy] (cal: established)
- ARC-04 MUST document consequential tradeoffs, migration risks and failure behavior. [Local proposed policy] (cal: established)
- ARC-05 SHOULD enforce documented dependency rules mechanically (an import test or lint rule); an unchecked rule drifts. [Local proposed policy] (cal: gap)
- ARC-06 MUST keep README and architecture documents consistent with the commands, routes, packages and files they name, in the same change. [Local proposed policy] (cal: gap)
- ARC-07 SHOULD give each persisted aggregate a single writer and explicit state transitions owned by the domain model; MUST enforce a declared transition table on every status write. [Local proposed policy] (cal: mixed)
- ARC-08 SHOULD keep transport handlers thin: decode, authorize, call one service method, encode. Business rules, store access and worker pools live in services. [Local proposed policy] (cal: gap)
- ARC-09 MUST use one error contract per API: errors leave as catalog codes through one boundary, never as internal text in a response body. [Local proposed policy] (cal: gap)
- ARC-10 SHOULD delete dead code and parallel implementations; one implementation per behaviour, with only the format-specific parsing separate. [Local proposed policy] (cal: gap)

Verification: explain why the chosen boundary is needed and compare the simplest viable alternative. Run every command a changed document names. Avoid introducing network services solely to organize code. How-to: knowledge/guides/go-service/.
