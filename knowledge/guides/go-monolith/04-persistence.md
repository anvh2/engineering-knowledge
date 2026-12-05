---
title: Modular monolith persistence
description: Shared database usage and explicit transaction and aggregate ownership.
group: architecture
capabilities: architecture, go-monolith
---
# Modular monolith persistence

A shared database is acceptable; logical ownership remains explicit. One authoritative writer per aggregate (ARC-07). Stores own queries and transaction execution; modules own business transaction boundaries. Delegate cross-module mutations to owners; use explicit transaction contracts for atomic coordination. Preserve migrations and data integrity. Apply shared database standards and engine guides. Separate operational and analytical stores only for concrete needs; analytical projections are not operational authority. No remote calls inside transactions (DB-10).
