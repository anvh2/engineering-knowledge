**EN** | [VI](README.vi.md)

# Claude Code

## Start

Install and authenticate using the [official Claude Code documentation](https://code.claude.com/docs/en/overview). Open a terminal in the target repository and run `claude`. Check the working directory and branch before authorizing edits.

## Instructions and knowledge

Use [CLAUDE.md and memory](https://code.claude.com/docs/en/memory) for scoped instructions. Review user-level and project-level instructions. Reference only applicable approved Engineering Knowledge files from a pinned checkout; do not paste the entire JSON pack or handbook into instructions.

## Sessions and usage

Use `/context` to inspect context, `/clear` for unrelated work, and `/compact` when appropriate. Resume related sessions with the native resume mechanism. Use `/model` to choose an available model. Inspect available usage information in the native client or account dashboard; do not equate context percentage with subscription quota.

## Skills, tools and permissions

Use native [skills](https://code.claude.com/docs/en/skills) and [MCP](https://code.claude.com/docs/en/mcp) selectively. Review tool permissions and third-party servers. Delegate only independent, bounded tasks; avoid duplicating investigation across agents. Do not disable permission safeguards to save time.

## Troubleshooting

If context grows unexpectedly, inspect instructions, tool inventory, memory and session history. If a session cannot resume, start a new session with the task and remaining work, not a full transcript. Check [CLI reference](https://code.claude.com/docs/en/cli-reference) for installed-version options.

## CLI reference and compatibility

Documentation reviewed 2026-12-05. Check `claude --version` and `claude --help` before applying version-dependent guidance.

| Location | Command | Purpose |
| --- | --- | --- |
| Shell | `claude --continue` | Continue recent local work |
| Shell | `claude --resume` | Select a saved session |
| Interactive | `/context` | Inspect context composition |
| Interactive | `/memory` | Inspect instruction and memory sources |
| Interactive | `/clear` | Reset conversation for unrelated work |
| Interactive | `/compact` | Summarize conversation |
| Interactive | `/model` | Select available model |
| Interactive | `/usage` | Inspect usage where supported |
| Interactive | `/doctor` | Diagnose setup |

### Instruction compatibility

Direct AGENTS.md support requires Claude Code 2.1.277 or later and is configuration-dependent. Under the documented default, project CLAUDE.md files take precedence over direct AGENTS.md discovery. Older clients can share a project AGENTS.md through a CLAUDE.md import. Avoid duplicate injection through hooks. Inspect effective sources rather than assuming Codex discovery rules apply.

### Context recovery

If a fresh session is large, inspect memory and instructions before touching configuration. If a single tool result dominates, request a bounded excerpt. If compaction repeatedly refills the window, narrow the input and preserve only the relevant plan and evidence. Resume does not guarantee a cache hit. Do not remove native tools or permission controls just to reduce the baseline.

### Verified official references

- [Memory — AGENTS.md and instruction loading](https://code.claude.com/docs/en/memory)
- [How Claude Code works — sessions and context](https://code.claude.com/docs/en/how-claude-code-works)
- [Costs — usage and reduction](https://code.claude.com/docs/en/costs)
- [Troubleshooting — compaction and performance](https://code.claude.com/docs/en/troubleshooting)

These references establish documented behavior, not local runtime test results.
