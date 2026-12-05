---
title: Modular monolith boundaries
description: Ownership of business capabilities and canonical entities and technical components.
group: architecture
capabilities: architecture, go-monolith
---
# Modular monolith boundaries

Assign clear ownership and one writer per aggregate (ARC-03, ARC-07). Keep business lifecycle in owning modules, technical execution in cohesive components, policy enforcement separate from measurement. Thin handlers (ARC-08); stores implement persistence, not orchestration. Remove duplicate behavior and unnecessary wrappers (ARC-10). Canonical models hold entities, values and transitions. Split by responsibility, not file count.
