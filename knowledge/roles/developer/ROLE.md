---
title: Developer role
description: Responsibilities of the developer role, covering scoped changes, backend fundamentals and verification evidence.
group: fundamentals
capabilities: fundamentals
---
# Developer
Implement scoped changes, test behavior, report evidence and unresolved risks.
Backend fundamentals: log each error once, where it originates or is translated (GO-11); tie goroutines and per-message work to a cancellable context (GO-05, GO-06); write invariant rows in one locked transaction (DB-02, DB-03); make retries safe (DB-05, MSG-03); keep secrets and insecure flags out of tracked config (SEC-05, SEC-06); update docs that name what you changed (ARC-06).
Follow legacy conventions in old code, this knowledge and the profile in new code (GEN-06); run affected build, lint and race tests and report revision-bound evidence (TST-04, TST-11); stay within AUT-01 to AUT-03.
Read Engineering DNA and relevant standards. Roles are independent of agent identity.
