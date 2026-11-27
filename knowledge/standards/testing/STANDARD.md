# Testing standard
Status: draft; calibrated against two production Go services (2026-11-28); owner approval pending.

- TST-01 SHOULD cover changed behavior with appropriate tests, including relevant edge cases. [G3] (cal: gap)
- TST-02 SHOULD verify assertions actually detect the defect or regression they target. [G3]
- TST-03 SHOULD favor deterministic tests and behavior-focused assertions over implementation coupling. [Local proposed policy]
- TST-04 MUST disclose incomplete, skipped or failing verification; never present an unexecuted check as passing. [Local proposed policy]
- TST-05 MUST NOT merge a `t.Skip` without a reason naming a tracking issue; skipping failing tests to unblock a release needs explicit approval and a follow-up. [Local proposed policy] (cal: gap)
- TST-06 MUST gate tests that need real infrastructure behind a build tag or explicit opt-in; default `go test ./...` stays hermetic and never writes to shared environments. [L2] (cal: mixed)
- TST-07 SHOULD give state machines, money and authorization checks and idempotency paths table-driven tests of allowed and forbidden cases. [Local proposed policy] (cal: gap)
- TST-08 SHOULD prefer small hand-written fakes at consumer interfaces when semantics matter (expiry, locking, copy-on-read); generated mocks are acceptable for wide boundaries; owner decision D-03. [Local preference] (cal: mixed)
- TST-09 SHOULD have test helpers fail fast with a message that names the failed setup step. [G4]

Verification: run the project's unit command with `-race`; list skipped tests (`grep -rn 't.Skip'`) and confirm each has a reason; show the documented command for gated tests.
