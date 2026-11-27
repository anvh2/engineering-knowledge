# Security standard
Status: draft industry baseline.

- SEC-01 MUST restrict privileges to required operations and deny unauthorized access by default. [S1]
- SEC-02 MUST enforce authorization at the trusted boundary for every protected request, including object access. [S1]
- SEC-03 MUST test permitted and forbidden access paths, including cross-project or cross-organization access where relevant. [S1]
- SEC-04 MUST keep credentials and private data out of logs, commits and distributable knowledge. [Local proposed policy]

Verification: inspect enforcement points, test unauthorized access and audit secret handling. Authentication alone is not authorization.
