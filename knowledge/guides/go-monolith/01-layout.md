---
title: Modular monolith layout
description: Capability-oriented packages and composition root for a single deployable Go application.
group: architecture
capabilities: architecture, go-monolith
---
# Modular monolith layout

Use one deployable application with explicit internal boundaries (ARC-01, ARC-02).

```text
cmd/
config/
db/migrations/
docs/
internal/
  modules/<capability>/
  models/<domain>/
  handler/
  store/
  external/
  pkg/
tests/
tools/
```
Group business capabilities under modules, not database tables. Nest cohesive subdomains. First-class technical components may live directly under internal when justified. No speculative placeholders. Group canonical models by domain. cmd owns wiring and lifecycle. Apply GEN-06, TST-15, TST-16 and ARC-11.
