**EN** | [VI](README.vi.md)

# Engineering workflows

## Task contract

Specify objective, repository and revision, allowed scope, constraints, acceptance criteria and expected evidence. Ask the agent to inspect existing implementation before changing it.

## Implement and review

1. Inspect applicable standards and current code.
2. Plan bounded changes; ask for approval when scope or risk changes.
3. Implement and run targeted deterministic checks.
4. Review the diff independently against acceptance criteria.
5. Revise only confirmed findings; distinguish blocked checks from failures.
6. Obtain human acceptance before merge or release.

## Prompt example

```text
Implement the requested change in the assigned repository.
Follow applicable approved engineering standards.
Keep unrelated files unchanged.
Run targeted tests and report exact commands and results.
Report blockers and unverified criteria; do not claim success without evidence.
Do not merge or deploy without approval.
```

## Integration

For manual Claude Code or Codex use, reference the applicable files in a pinned Engineering Knowledge checkout through native project instructions. For Agentic Engineering, use the approved knowledge source or generated pack where supported by the installed version. Assign only applicable roles and standards. Verify actual context loading rather than assuming import equals injection. Keep handbook outside all automatic imports.
