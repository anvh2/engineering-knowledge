# Messaging and callbacks standard
Status: draft; derived from calibration of two production Go services (2026-11-28); owner approval pending. Details: knowledge/references/backend-data/REFERENCE.md.

- MSG-01 MUST persist an inbound notification, or its effect, durably before acknowledging it. [Local proposed policy] (cal: established)
- MSG-02 MUST publish state-change events from the same transaction as the state (transactional outbox or change data capture), not by a separate write to the broker. [M1] (cal: established)
- MSG-03 MUST make consumers idempotent: deduplicate by key, or treat the event as a trigger that recomputes from source data. [M1] (cal: established)
- MSG-04 MUST classify handler failures: permanent (malformed, unknown, not applicable) is acknowledged and recorded where an operator can find it; transient is retried with bounded exponential backoff and jitter. Never drop a message with only a log line. [A1] (cal: mixed)
- MSG-05 MUST derive per-message context from the consumer session and propagate trace values; shutdown stops intake and waits for in-flight handlers. [L1, U1] (cal: gap)
- MSG-06 SHOULD confirm external outcomes with a scheduled reconciliation that queries the source of truth until a final answer or a deadline, instead of trusting one callback. [Local proposed policy] (cal: established)
- MSG-07 SHOULD create long-lived clients (schema registry, HTTP, gRPC) once per consumer, not per message. [Local proposed policy] (cal: mixed)

Verification: for each consumer, state its ack point, what happens to a poison message, the idempotency mechanism, and how shutdown drains it.
