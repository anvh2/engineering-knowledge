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
