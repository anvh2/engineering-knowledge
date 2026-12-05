**EN** | [VI](README.vi.md)

# OpenAI Codex

## Start

Install and authenticate using the [official Codex documentation](https://developers.openai.com/codex/cli). Open the target repository and run `codex`. Verify the working directory, branch, sandbox and approval policy.

## Instructions and knowledge

Use scoped [AGENTS.md instructions](https://developers.openai.com/codex/guides/agents-md). Inspect effective user and project instructions, including nested directory scope. Do not assume every ancestor file is loaded. Reference applicable approved Engineering Knowledge from a pinned revision; never inject the handbook or entire pack.

## Sessions and models

Use native session resume for related tasks; start a fresh session for unrelated work. Choose a supported model and reasoning effort using the native client or documented configuration. Consult the installed client's help and [CLI reference](https://developers.openai.com/codex/cli/reference) before using flags or interactive commands. Interactive slash commands are not necessarily shell arguments.

## Tools and safety

Use native [skills](https://developers.openai.com/codex/skills) and [MCP](https://developers.openai.com/codex/mcp) only as needed. Keep sandbox and approval boundaries. Do not grant unrestricted access merely to bypass a failing test; report environmental blockers separately from product defects.

## Usage and troubleshooting

Inspect native usage/status information where available. Distinguish cached input, uncached input and output; check whether reasoning is already included in output. Do not sum cumulative counters as turn deltas. Check effective configuration and session identity before diagnosing caching or model-selection problems.

## CLI reference and compatibility

Documentation reviewed 2026-12-05. Check `codex --version` and `codex --help` for the installed release.

| Location | Command | Purpose |
| --- | --- | --- |
| Shell | `codex resume` | Select an existing session |
| Shell | `codex resume --last` | Resume recent work in the current directory |
| Shell | `codex review --help` | Inspect review options |
| Shell | `codex mcp list` | Inventory configured MCP servers |
| Shell | `codex login status` | Check authentication mode |
| Interactive | `/status` | Inspect session configuration and usage when supported |

Do not run `codex /status` in a shell: an interactive command may be interpreted as a prompt. Use the installed client's command picker if a slash command is unavailable.

### Instruction discovery

Codex uses global guidance in CODEX_HOME (normally ~/.codex) and project guidance from the repository root toward the working directory. An override file can replace ordinary instructions at its scope. The documented default combined project instruction limit is 32 KiB, configurable through project_doc_max_bytes. Prefer scoped, concise instructions over increasing this limit. Check actual working directory and effective configuration after resuming.

### Troubleshooting

If instructions are missing, check the active home directory, overrides, fallback filenames and size limit. If a test fails because of sandbox restrictions, report the blocked check and seek authorized verification rather than disabling the sandbox. If usage is unexpectedly high, inspect request scope and repeated tool output before changing models.

### Verified official references

- [AGENTS.md — discovery and troubleshooting](https://learn.chatgpt.com/docs/agent-configuration/agents-md)
- [Developer commands — resume, review, MCP and interactive status](https://learn.chatgpt.com/docs/developer-commands?surface=cli)

These references establish documented behavior, not local runtime test results.
