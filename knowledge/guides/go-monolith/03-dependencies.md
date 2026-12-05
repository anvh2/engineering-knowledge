---
title: Modular monolith dependencies
description: Acyclic imports and explicit constructor wiring with mechanical boundary checks.
group: architecture
capabilities: architecture, go-monolith
---
# Modular monolith dependencies

Wire concrete implementations at cmd. Prefer direct Go calls and narrow consumer-owned interfaces (GO-03). Models must not import higher layers. Stores and adapters must not import business orchestration. Technical components must not depend on product-specific callers. Document permitted imports as a DAG. Avoid parent-child import cycles; wire implementations at cmd. Enforce via go list and validators under tools/ (ARC-05, ARC-11), never application startup.

Default direction: cmd -> handlers -> modules -> stores, technical components and external adapters -> canonical models. cmd may wire all layers; modules may call other modules along a documented acyclic dependency graph. Handlers may use a single store for simple reads under ARC-08. Models contain no persistence access or orchestration. Shared utilities must not import callers. Direct calls are valid; do not create interfaces solely to satisfy the diagram.
