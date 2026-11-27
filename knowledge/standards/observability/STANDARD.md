# Observability standard
Status: draft; calibrated against two production Go services (2026-11-28); owner approval pending.

- OBS-01 SHOULD monitor user-visible latency, demand, failures and resource pressure where applicable. [R1]
- OBS-02 SHOULD alert on actionable symptoms rather than indiscriminately paging for internal events. [R1]
- OBS-03 SHOULD distinguish internal instrumentation from externally observable behavior. [R1]
- OBS-04 MUST exclude secrets, tokens, payment data and sensitive personal data from logs and traces; log identifiers, not whole request or response objects. [S3] (cal: mixed)
- OBS-05 SHOULD log an unexpected error once, with operation name and identifiers; the message MUST describe what the code actually did. [G4] (cal: mixed)
- OBS-06 SHOULD carry trace context from requests and messages into logs and downstream calls. [Local proposed policy] (cal: mixed)

Verification: demonstrate that failures can be diagnosed and that alerts have a meaningful response. Scale instrumentation to system complexity.
