# Code review standard
Status: draft; calibrated against two production Go services (2026-11-28); owner approval pending.

- REV-01 SHOULD assess design fit, functional correctness, complexity and test effectiveness before stylistic preferences. [G3]
- REV-02 SHOULD examine concurrency risks and request demonstrations for behavior difficult to verify from the diff. [G3]
- REV-03 MUST identify actionable findings with evidence, impact and location; distinguish blockers from suggestions. [Local proposed policy]
- REV-04 SHOULD check backend risk areas on every service change: transaction and lock scope, remote calls inside transactions, idempotency, retry and ack semantics, cache keys, goroutine lifetime, error boundary, secrets in config, and documentation drift. See the code-review skill. [Local proposed policy]

Verification: inspect surrounding code, not only changed lines; state unverified behavior explicitly.
