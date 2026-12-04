---
title: Modular monolith evolution
description: Scoped refactoring and compatibility preservation with evidence-based module extraction.
group: architecture
capabilities: architecture, go-monolith
---
# Modular monolith evolution

Existing code is active by default (GEN-06). For explicit restructuring, inventory files and imports, map responsibilities, preserve behavior and data, migrate tests and generated bindings, verify exact revision. Remove obsolete wrappers and duplicate paths with evidence (ARC-10). Merged or deployed code is not automatically legacy. Keep unrelated changes outside scope. GO-14 is a review prompt, not a rigid limit. Extract services only for demonstrated deployment, scaling, ownership or isolation needs; document migration and failure behavior (ARC-04).
