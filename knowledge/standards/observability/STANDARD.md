# Observability standard
Status: draft industry baseline.

- OBS-01 SHOULD monitor user-visible latency, demand, failures and resource pressure where applicable. [R1]
- OBS-02 SHOULD alert on actionable symptoms rather than indiscriminately paging for internal events. [R1]
- OBS-03 SHOULD distinguish internal instrumentation from externally observable behavior. [R1]
- OBS-04 MUST exclude sensitive values from diagnostic output. [Local proposed policy]

Verification: demonstrate that failures can be diagnosed and that alerts have a meaningful response. Scale instrumentation to system complexity.
