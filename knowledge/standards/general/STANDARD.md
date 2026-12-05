---
title: General engineering standard
description: Baseline rules for direct designs, verified completion, conventions, code generation and changes to legacy code.
group: fundamentals
capabilities: fundamentals
---
# General engineering standard
Status: approved; owner-approved baseline (D-01).

- GEN-01 SHOULD favor understandable, direct solutions over clever or speculative abstractions. Explain unusual tradeoffs. [G1,G3]
- GEN-02 MUST establish intended behavior and relevant failure cases before declaring completion. [G3]
- GEN-03 SHOULD follow established conventions only when compatible with applicable standards and the approved target architecture; document justified divergence. [G1]
- GEN-04 MUST distinguish verified results from assumptions and disclose skipped checks. [Local approved policy D-01]
- GEN-05 SHOULD prefer the project's code generation tools (mocks, queries, protobuf, clients) over handwritten equivalents, and use the generator and version the project already configures. Never edit generated files. [Local approved policy D-27]
- GEN-06 MUST treat existing code as active unless the owner or approved project documentation explicitly designates a scoped legacy exception with affected rules and compatibility, operational or migration justification. Existence, age, commits, merges and deployment to any environment do not establish legacy status. Apply current standards within the assigned scope, including explicit refactoring and restructuring; preserve required behavior, data and external contracts unless authorized to change them. Avoid unrelated refactoring independently of legacy status. Cite approved exceptions; never use them to bypass correctness, security, data integrity or verification. [Local approved policy D-27, D-56]

Verification: inspect the diff against requirements; run repository checks. Avoid adding generic extension points for hypothetical consumers.
