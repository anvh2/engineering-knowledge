---
title: Messaging and callbacks standard
description: Rules for durable acknowledgement, outbox publishing, idempotent consumers, retries, consumer lifecycle and reconciliation.
group: integration
capabilities: integration
---
# Messaging and callbacks standard
Status: draft; calibrated 2026-11-28; approval tags per ENGINEERING.md. Details: knowledge/references/backend-data/REFERENCE.md.

- MSG-01 MUST persist an inbound notification, or its effect, durably before acknowledging it. [Local proposed policy] (cal: established)
- MSG-02 MUST record state-change events atomically with state (transactional outbox or change data capture); publish after commit, never directly inside the transaction (DB-10). [M1] (cal: established)
- MSG-03 MUST make consumers idempotent: deduplicate by key, or treat the event as a trigger that recomputes from source data. [M1] (cal: established)
- MSG-04 MUST classify handler failures: permanent (malformed, unknown, not applicable) is acknowledged and recorded where an operator can find it; transient is retried with bounded exponential backoff and jitter; a message that exhausts its retries goes to a dead-letter destination instead of blocking the partition. Never drop a message with only a log line. [A1; Local approved policy D-31] (cal: mixed)
- MSG-05 MUST derive per-message context from the consumer session and propagate trace values; `Start` launches tracked work and `Close` stops intake and waits for in-flight handlers. [L1, U1; Local approved policy D-31] (cal: gap)
- MSG-06 SHOULD confirm external outcomes with a scheduled reconciliation that queries the source of truth until a final answer or a deadline, instead of trusting one callback. [Local approved policy D-31] (cal: established)
- MSG-07 SHOULD create long-lived clients (schema registry, HTTP, gRPC) once per consumer, not per message. [Local proposed policy] (cal: mixed)
- MSG-08 SHOULD use the shared consumer implementation (shared kit or one internal package) instead of copying consumer loops into each service; fix lifecycle and retry defects there once. [Local approved policy D-31] (cal: gap)

Verification: for each consumer, state its ack point, what happens to a poison message, the idempotency mechanism, and how shutdown drains it.
