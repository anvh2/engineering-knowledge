# Security standard
Status: draft; calibrated against two production Go services (2026-11-28); owner approval pending.

- SEC-01 MUST restrict privileges to required operations and deny unauthorized access by default; an empty grant means no access. [S1] (cal: established)
- SEC-02 MUST enforce authorization at the trusted boundary for every protected request, including object ownership. Return not-found for objects the caller does not own when existence is sensitive. [S1] (cal: established)
- SEC-03 MUST test permitted and forbidden access paths, including cross-tenant access where relevant. [S1] (cal: mixed)
- SEC-04 MUST keep credentials and private data out of logs, commits and distributable knowledge. [Local proposed policy]
- SEC-05 MUST NOT commit secrets, including in default, sample or sandbox config files copied into images. Inject at runtime from a secret store; rotate any secret that was committed; scan for secrets before merge. [S2] (cal: gap)
- SEC-06 MUST keep TLS certificate and message-signature verification enabled outside local development; config validation rejects insecure flags in other environments. [Local proposed policy] (cal: mixed)
- SEC-07 MUST treat third-party callbacks and browser returns as untrusted: verify signatures with constant-time comparison, match reference, account, amount and currency to stored state, and use an unverified message only as a trigger to query the provider. [Local proposed policy] (cal: established)
- SEC-08 MUST redirect only to a server-stored or allow-listed destination, never one taken from the request. [Local proposed policy] (cal: established)
- SEC-09 MUST bound untrusted input: request bodies, downloads (size and timeout), and archives (entry count, per-entry and total uncompressed size, paths confined to the target directory). [Local proposed policy] (cal: mixed)

Verification: inspect enforcement points, test unauthorized access and audit secret handling (`git grep` for key, secret, password, token in tracked config). Authentication alone is not authorization.
