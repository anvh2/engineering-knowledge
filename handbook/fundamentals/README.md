**EN** | [VI](README.vi.md)

# AI engineering fundamentals

- **Native first:** use the harness's own tools, session lifecycle, compaction and caching. Do not recreate them without evidence of a gap.
- **Minimum sufficient context:** provide the objective, constraints, relevant files and acceptance criteria; let the agent discover details.
- **Progressive disclosure:** keep instructions short; load detailed guides only when needed.
- **Context hygiene:** distinguish available, loaded and actually used content. Inspect global and project instructions before removing anything; preserve security and approval rules.
- **Session continuity:** resume related work; start fresh for unrelated tasks. Reuse does not guarantee a cache hit.
- **Model selection:** choose the least expensive model and reasoning effort that meets the task's quality requirements; escalate for demonstrated complexity.
- **Quota awareness:** context capacity, input/output usage, cached input, cost and subscription limits are different measurements.
- **Evidence first:** verify changes using reproducible tests, diffs and exact commit identifiers.
- **Human control:** require approval for destructive actions, production changes and release decisions.

## Measure before optimizing

Compare equivalent tasks with the same model, effort, repository revision and acceptance criteria. Record quality, elapsed time, usage and human intervention. Do not infer savings from file size or context estimates alone.

## Context and token efficiency playbook

Context is the working set available to the model, not the sum of tokens consumed across requests. A long session may repeatedly process earlier material. Cached input is still input; its billing treatment depends on the provider. Subscription quota cannot be reconstructed from token counts alone.

| Signal | What to investigate |
| --- | --- |
| Large fresh-session baseline | Effective instructions, memory index, tool descriptions and skill discovery |
| Rapid growth during work | Large logs, repeated file reads, verbose test output and duplicated prompts |
| Low cache reuse | Changed prefix, model/configuration changes, cache lifetime and request boundaries |
| Many review turns | Ambiguous acceptance criteria, missing evidence or unclear ownership |

Recommended procedure:

1. Record client version, model, effort, repository revision and initial context.
2. Inventory instruction sources and their scope; distinguish discovery from actual loading.
3. Keep mandatory security and approval constraints. Move unrelated reusable procedures to scoped skills only after review.
4. Back up before changing configuration; change one variable and repeat the baseline.
5. Compare accepted outcomes, not just token counts. Restore changes if quality or safety regresses.

For example, a synthetic request with 8,000 uncached and 32,000 cached input tokens has 40,000 input tokens and an 80% cache-read share. This is not an 80% cost or quota reduction. Do not add reasoning tokens twice if the provider includes them in output. Check whether telemetry is cumulative or per request.

## Model and delegation decisions

Use routine effort for bounded edits and deterministic checks. Escalate for ambiguous architecture, concurrency, security or difficult debugging. A second agent is useful for independent review, not for repeating the entire implementation. Give reviewers a diff, acceptance criteria and relevant evidence. Keep runtime-only checks with the operator who can actually observe them.

These are engineering recommendations, not provider guarantees.
