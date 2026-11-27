# Delivery standard
Status: draft; calibrated against two production Go services (2026-11-28); owner approval pending.

- DEL-01 SHOULD keep changes focused and reviewable; split large rewrites into increments that each build and pass tests. [G3] (cal: mixed)
- DEL-02 MUST preserve unrelated user changes and respect repository authorization for publishing or merging. [Local proposed policy]
- DEL-03 MUST record verification evidence and remaining risks in the delivery report. [Local proposed policy]
- DEL-04 SHOULD keep CI-enforced lint and test configuration in the repository, or reproducible locally with one documented command. [Local proposed policy] (cal: gap)
- DEL-05 SHOULD write commit messages that state why, with a body for non-trivial changes and the tracker ID when the team uses one. [Local preference] (cal: mixed)

Verification: inspect final diff and CI results; document rollout and rollback for risky changes, including config and migration order.
