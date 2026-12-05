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
