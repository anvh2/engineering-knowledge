---
title: Security standard
description: Rules for authorization, secrets, TLS verification, callbacks, redirects, untrusted input, configuration dumps and security lint.
group: security
capabilities: security
---
# Security standard
Status: draft; calibrated 2026-11-28; approval tags per ENGINEERING.md.

- SEC-01 MUST restrict privileges to required operations and deny unauthorized access by default; an empty grant means no access. [S1] (cal: established)
- SEC-02 MUST enforce authorization at the trusted boundary for every protected request, including object ownership. Return not-found for objects the caller does not own when existence is sensitive. [S1] (cal: established)
- SEC-03 MUST test permitted and forbidden access paths, including cross-tenant access where relevant. [S1] (cal: mixed)
- SEC-04 MUST keep credentials and private data out of logs, commits and distributable knowledge. [Local proposed policy]
- SEC-05 MUST NOT commit secrets, including in default, sample, sandbox or test config files copied into images. Inject at runtime from a secret store; rotate any secret that was committed. [S2; Local approved policy D-08] (cal: gap)
- SEC-06 MUST keep TLS certificate and message-signature verification enabled outside local development; config validation rejects insecure flags in other environments. [Local proposed policy] (cal: mixed)
- SEC-07 MUST treat third-party callbacks and browser returns as untrusted: verify signatures with constant-time comparison, match reference, account, amount and currency to stored state, and use an unverified message only as a trigger to query the provider. [Local proposed policy] (cal: established)
- SEC-08 MUST redirect only to a server-stored or allow-listed destination, never one taken from the request. [Local proposed policy] (cal: established)
- SEC-09 MUST bound untrusted input: request bodies, downloads (size and timeout), and archives (entry count, per-entry and total uncompressed size, paths confined to the target directory). [Local proposed policy] (cal: mixed)
- SEC-10 MUST NOT print, log or dump configuration that contains secret fields, in any environment; secret fields serialize as redacted (`json:"-"` or a redacting type). [Local approved policy D-23, D-32] (cal: gap)
- SEC-11 MUST NOT store credentials or personal data (user identifiers, contacts, audience lists) in source or tracked data files; load them at run time from the secret store or system of record. [Local approved policy D-32] (cal: gap)
- SEC-12 MUST NOT disable security lint checks (for example gosec rules) globally; suppress a finding only at its line with a reason. CI MUST run `govulncheck` and a secret scanner (DEL-06). [Local approved policy D-32] (cal: gap)

Verification: inspect enforcement points, test unauthorized access, audit tracked config for secrets. Authentication alone is not authorization.
