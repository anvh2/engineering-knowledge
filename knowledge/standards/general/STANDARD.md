# General engineering standard
Status: draft industry baseline. Owner calibration pending.

- GEN-01 SHOULD favor understandable, direct solutions over clever or speculative abstractions. Explain unusual tradeoffs. [G1,G3]
- GEN-02 MUST establish intended behavior and relevant failure cases before declaring completion. [G3]
- GEN-03 SHOULD follow established conventions unless a documented improvement warrants divergence. [G1]
- GEN-04 MUST distinguish verified results from assumptions and disclose skipped checks. [Local proposed policy]

Verification: inspect the diff against requirements; run repository checks. Avoid adding generic extension points for hypothetical consumers.
