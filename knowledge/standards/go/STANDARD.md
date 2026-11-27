# Go standard

Status: draft; not calibrated against owner repositories.

## Proposed rules
Format with gofmt. Pass context explicitly for cancellable operations. Return errors for expected failures; preserve meaningful error identity. Prefer small consumer-owned interfaces where useful. Manage goroutine termination and resource cleanup. Check repository-pinned toolchain and lint configuration.

## Sources to validate
G1,U1,L1 (see research/sources.md).

## Review checklist
Confirm applicability, exceptions, examples and verification commands before promotion.
