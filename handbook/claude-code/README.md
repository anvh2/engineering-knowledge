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
