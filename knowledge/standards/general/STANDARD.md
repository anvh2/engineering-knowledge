---
title: General engineering standard
description: Baseline rules for direct designs, verified completion, conventions, code generation and changes to legacy code.
group: fundamentals
capabilities: fundamentals
---
# General engineering standard
Status: draft industry baseline. Owner calibration pending except where a rule cites an approved decision.

- GEN-01 SHOULD favor understandable, direct solutions over clever or speculative abstractions. Explain unusual tradeoffs. [G1,G3]
- GEN-02 MUST establish intended behavior and relevant failure cases before declaring completion. [G3]
- GEN-03 SHOULD follow established conventions unless a documented improvement warrants divergence. [G1]
- GEN-04 MUST distinguish verified results from assumptions and disclose skipped checks. [Local proposed policy]
- GEN-05 SHOULD prefer the project's code generation tools (mocks, queries, protobuf, clients) over handwritten equivalents, and use the generator and version the project already configures. Never edit generated files. [Local approved policy D-27]
- GEN-06 MUST, when modifying legacy code, follow that code's existing conventions and keep the change to the requested scope; refactor only what the change requires. New code follows this knowledge and the project profile. [Local approved policy D-27]

Verification: inspect the diff against requirements; run repository checks. Avoid adding generic extension points for hypothetical consumers.
