# Testing standard
Status: draft industry baseline.

- TST-01 SHOULD cover changed behavior with appropriate tests, including relevant edge cases. [G3]
- TST-02 SHOULD verify assertions actually detect the defect or regression they target. [G3]
- TST-03 SHOULD favor deterministic tests and behavior-focused assertions over implementation coupling. [Local proposed policy]
- TST-04 MUST disclose incomplete, skipped or failing verification; never present an unexecuted check as passing. [Local proposed policy]

Verification: run relevant unit/integration checks using project instructions; add a regression case for bug fixes where feasible.
