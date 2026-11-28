---
title: Observability standard
description: Rules for monitoring, actionable alerts, safe log content, logging each error once and trace propagation.
group: operations
capabilities: observability
---
# Observability standard
Status: draft; calibrated 2026-11-28; approval tags per ENGINEERING.md.

- OBS-01 SHOULD monitor user-visible latency, demand, failures and resource pressure where applicable. [R1]
- OBS-02 SHOULD alert on actionable symptoms rather than indiscriminately paging for internal events. [R1]
- OBS-03 SHOULD distinguish internal instrumentation from externally observable behavior. [R1]
- OBS-04 MUST exclude secrets, tokens, payment data and sensitive personal data from logs and traces; log identifiers and the fields needed to diagnose, never whole requests, responses or configuration. [S3; Local approved policy D-23] (cal: mixed)
- OBS-05 MUST log an error once (GO-11), with the operation name and identifiers; the message MUST describe what the code actually did. [G4; Local approved policy D-09] (cal: mixed)
- OBS-06 SHOULD carry trace context from requests and messages into logs and downstream calls. [Local proposed policy] (cal: mixed)

Verification: demonstrate that failures can be diagnosed and that alerts have a meaningful response. Scale instrumentation to system complexity.
