---
title: Modular monolith communication
description: Direct calls and shared models with justified asynchronous communication.
group: architecture
capabilities: architecture, go-monolith
---
# Modular monolith communication

Prefer direct in-process Go calls. Reuse canonical models when semantics match; DTOs only for distinct transport, provider, projection or snapshot contracts. Use in-process events only for real asynchronous or decoupling needs; define delivery, ordering, failure and lifecycle. Persist durable work and recovery. Do not introduce HTTP, gRPC, brokers or processes solely to organize code (ARC-01, ARC-02).
