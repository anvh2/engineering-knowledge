**EN** | [VI](README.vi.md)

# Knowledge integration

This is a human setup guide, not an instruction file. Use an owner-approved revision; an approved manifest on an unmerged branch is not a published release.

## 1. Prepare a pinned checkout

From a directory outside the application repository:

```sh
git clone https://github.com/anvh2/engineering-knowledge.git
cd engineering-knowledge
git checkout --detach v1.0.0
git rev-parse HEAD
python3 scripts/export.py --check
```

The example uses the initial release tag; confirm it exists with git tag before checkout, or substitute an owner-approved commit SHA. Record the exact revision. Do not track a moving branch silently. If validation fails, stop and investigate rather than editing generated artifacts.

## 2. Select knowledge

Read manifest.json and choose approved bootstrap entries matching the assigned role and project languages. Missing roles or languages means unrestricted applicability. Load applicable guides, skills, references and lessons only when needed. The 24 KB bootstrap limit is a body-byte budget, not a token limit.

For example, a Go developer selects the engineering principles, developer role and applicable approved standards. A reviewer selects the reviewer role instead. Do not treat this example as an exhaustive list: the manifest is authoritative.

## 3. Configure Claude Code

In the application repository, inspect existing CLAUDE.md and user instructions. Preserve existing project constraints. Add a small scoped instruction block such as:

```markdown
## Engineering knowledge
Use the owner-approved Engineering Knowledge checkout at <absolute-path>.
Read manifest.json and the approved bootstrap entries applicable to
the assigned role and project languages.
Read on-demand entries only when needed for the task.
Do not import the entire pack or handbook.
Report conflicting rules before changing scope.
```

Replace the placeholder with the actual readable path. This is an instruction to discover knowledge, not proof that it has been loaded. For mandatory startup content, use native imports of explicitly selected files where supported, keeping the bootstrap budget. Do not import the entire directory. Inspect /memory and /context in a fresh session. See the [Claude Code guide](../claude-code/README.md).

## 4. Configure Codex

Add the same scoped block to the application's AGENTS.md, preserving existing instructions and nested scope. Do not copy all knowledge into a global AGENTS.md. Ensure the checkout is readable within the sandbox; if it is not, use an approved project-local copy of selected files or request scoped access. Do not weaken the sandbox. Verify effective instructions from the actual working directory in a fresh session. See the [Codex guide](../codex/README.md).

## 5. Configure Agentic Engineering

Use the knowledge-source or pack-import capability only if supported by the installed build. The following is an integration contract, not a guarantee of specific UI labels:

1. Select the approved source revision or its generated dist/knowledge-pack.json.
2. Verify source identity, version and entry integrity.
3. Assign roles, applicable standards and project languages.
4. Preview the execution context; verify that on-demand entries are not injected wholesale.
5. Run a bounded test task and inspect actual context and trace evidence.

Do not import handbook, research evidence or the whole repository as agent instructions. If the installed build cannot perform these steps, use the manual native setup above and record the missing capability.

## 6. Verify and update

Ask the agent to identify its assigned role, source revision and applicable rules, with file references. Cross-check against the manifest and native diagnostics; a self-report alone is not proof of loading. Use a small deterministic task and independent review. Record the result and any blocked checks.

When upgrading, review the source diff, validate the new pack, repeat the selection and smoke checks, and keep the old revision for rollback. Existing sessions may retain earlier instructions; start a fresh session for the new baseline.

[Back to handbook](../README.md)
