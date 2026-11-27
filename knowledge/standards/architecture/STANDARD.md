# Architecture standard
Status: draft industry baseline.

- ARC-01 SHOULD evaluate design in the context of the existing system before introducing new modules or services. [G3]
- ARC-02 SHOULD defer speculative extensibility until a concrete requirement exists. [G3]
- ARC-03 SHOULD make responsibilities, ownership and dependency boundaries clear. [Local proposed policy]
- ARC-04 MUST document consequential tradeoffs, migration risks and failure behavior. [Local proposed policy]

Verification: explain why the chosen boundary is needed and compare the simplest viable alternative. Avoid introducing network services solely to organize code.
