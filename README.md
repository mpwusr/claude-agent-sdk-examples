# Claude Agent SDK Examples

Practical Python examples for the [Claude Agent SDK](https://platform.claude.com/docs/en/agent-sdk/overview) — build production AI agents that read files, run commands, search the web, and edit code autonomously.

## Setup

```bash
git clone https://github.com/yourusername/claude-agent-sdk-examples.git
cd claude-agent-sdk-examples
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env  # Add your ANTHROPIC_API_KEY
```

## Examples

| # | Example | Pattern | Description |
|---|---------|---------|-------------|
| 01 | [Basic Agent](examples/01_basic_agent.py) | Read-only tools | Explore and summarize a codebase |
| 02 | [Bug Fixer](examples/02_bug_fixer.py) | Read + Edit | Find and fix bugs automatically |
| 03 | [Code Reviewer](examples/03_code_reviewer.py) | Subagents | Multi-agent review (security + style) |
| 04 | [Audit Hooks](examples/04_audit_hooks.py) | Pre/Post hooks | Log tool calls, block dangerous operations |
| 05 | [Session Resume](examples/05_session_resume.py) | Sessions | Multi-turn conversations with memory |
| 06 | [Research Agent](examples/06_research_agent.py) | WebSearch + Write | Web research and report generation |
| 07 | [MCP Playwright](examples/07_mcp_playwright.py) | MCP servers | Browser automation via Playwright |
| 08 | [CI Pipeline](examples/08_ci_pipeline.py) | Bash + Edit | Test-fix-retest automation loop |
| 09 | [Sandbox Redirect](examples/09_sandbox_redirect.py) | Hook + updatedInput | Redirect all writes to a sandbox directory |

## Key Concepts

### Tools
Control what your agent can do:

| Tools | Capability |
|-------|-----------|
| `Read`, `Glob`, `Grep` | Read-only analysis |
| `Read`, `Edit`, `Glob` | Analyze and modify code |
| `Read`, `Edit`, `Bash`, `Glob`, `Grep` | Full automation |
| `WebSearch`, `WebFetch` | Web research |
| `Task` | Spawn subagents |

### Permission Modes

| Mode | Behavior | Use case |
|------|----------|----------|
| `acceptEdits` | Auto-approves file edits | Trusted dev workflows |
| `bypassPermissions` | No prompts at all | CI/CD, automation |
| `default` | Requires `canUseTool` callback | Custom approval flows |

### Hooks
Intercept agent behavior at key execution points:

- **PreToolUse** — block, modify, or approve tool calls before execution
- **PostToolUse** — log, audit, or react after tool calls complete
- **Stop** — save state before the agent exits
- **SubagentStop** — track subagent completion

### Sessions
Maintain context across multiple exchanges using session IDs:

```python
# Capture session ID from first query
async for message in query(prompt="Analyze auth.py", ...):
    if hasattr(message, "subtype") and message.subtype == "init":
        session_id = message.session_id

# Resume with full context
async for message in query(prompt="Now find callers", options=ClaudeAgentOptions(resume=session_id)):
    ...
```

## References

- [Agent SDK Overview](https://platform.claude.com/docs/en/agent-sdk/overview)
- [Quickstart](https://platform.claude.com/docs/en/agent-sdk/quickstart)
- [Hooks](https://platform.claude.com/docs/en/agent-sdk/hooks)
- [Subagents](https://platform.claude.com/docs/en/agent-sdk/subagents)
- [Sessions](https://platform.claude.com/docs/en/agent-sdk/sessions)
- [MCP Servers](https://platform.claude.com/docs/en/agent-sdk/mcp)
- [Python SDK Reference](https://platform.claude.com/docs/en/agent-sdk/python)
