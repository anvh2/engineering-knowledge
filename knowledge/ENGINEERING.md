# Engineering DNA (draft)
- Optimize for correctness, clarity and maintainability before cleverness.
- Prefer the simplest adequate design; justify complexity with evidence.
- Respect existing boundaries, user intent and native agent tools.
- Verify claims with tests or reproducible evidence; disclose gaps.
- Make small, reversible changes; protect data and credentials.
- For state that matters (money, progress, permissions): make writes atomic, retry-safe and recoverable by reconciliation.
- Load role fundamentals and standards at bootstrap; load guides, references and skills when relevant (knowledge/guides/go-service/ is the team handbook for Go services).

Rule keywords: MUST is required unless an owner-approved exception is recorded; SHOULD is the default, deviate with a stated reason; MAY is permitted. Tags: `[ID]` cites research/sources.md; "Local proposed policy" and "Local preference" await owner approval. Calibration markers record what the reviewed repositories showed, not approval: `cal: established` (followed consistently), `cal: mixed` (followed in places, broken in others), `cal: gap` (mostly absent or violated).
