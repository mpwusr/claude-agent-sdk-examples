"""04 - Audit Hooks: Log and control agent behavior.

Demonstrates three hook patterns:
1. PreToolUse  — block writes to protected files (.env, secrets)
2. PreToolUse  — block dangerous shell commands
3. PostToolUse — log every tool call to an audit file

Usage:
    python examples/04_audit_hooks.py
"""

import asyncio
from datetime import datetime, timezone
from claude_agent_sdk import query, ClaudeAgentOptions, HookMatcher, AssistantMessage, ResultMessage

AUDIT_LOG = "./audit.log"
PROTECTED_PATTERNS = {".env", "secrets", "credentials", ".pem", ".key"}
DANGEROUS_COMMANDS = {"rm -rf /", "rm -rf ~", "mkfs", "dd if=", "> /dev/sd"}


async def protect_sensitive_files(input_data, tool_use_id, context):
    """Block writes to sensitive files."""
    file_path = input_data.get("tool_input", {}).get("file_path", "")
    file_name = file_path.split("/")[-1].lower()

    for pattern in PROTECTED_PATTERNS:
        if pattern in file_name:
            print(f"  [HOOK] Blocked write to protected file: {file_path}")
            return {
                "hookSpecificOutput": {
                    "hookEventName": input_data["hook_event_name"],
                    "permissionDecision": "deny",
                    "permissionDecisionReason": f"Protected file pattern '{pattern}' detected in {file_path}",
                }
            }
    return {}


async def block_dangerous_commands(input_data, tool_use_id, context):
    """Block dangerous shell commands."""
    command = input_data.get("tool_input", {}).get("command", "")

    for dangerous in DANGEROUS_COMMANDS:
        if dangerous in command:
            print(f"  [HOOK] Blocked dangerous command: {command[:80]}")
            return {
                "hookSpecificOutput": {
                    "hookEventName": input_data["hook_event_name"],
                    "permissionDecision": "deny",
                    "permissionDecisionReason": f"Dangerous command pattern detected: {dangerous}",
                }
            }
    return {}


async def audit_logger(input_data, tool_use_id, context):
    """Log every tool call to an audit file."""
    tool_name = input_data.get("tool_name", "unknown")
    tool_input = input_data.get("tool_input", {})
    timestamp = datetime.now(timezone.utc).isoformat()

    # Extract the most relevant field for each tool type
    detail = ""
    if "file_path" in tool_input:
        detail = tool_input["file_path"]
    elif "command" in tool_input:
        detail = tool_input["command"][:120]
    elif "pattern" in tool_input:
        detail = tool_input["pattern"]

    log_line = f"{timestamp} | {tool_name:12s} | {detail}\n"

    with open(AUDIT_LOG, "a") as f:
        f.write(log_line)

    return {}


async def main():
    print("--- Audit Hooks Agent ---\n")
    print(f"Audit log: {AUDIT_LOG}\n")

    async for message in query(
        prompt=(
            "Explore this project: list all Python files, read any config files, "
            "and summarize what this project does."
        ),
        options=ClaudeAgentOptions(
            allowed_tools=["Read", "Glob", "Grep", "Bash"],
            permission_mode="acceptEdits",
            hooks={
                "PreToolUse": [
                    HookMatcher(matcher="Write|Edit", hooks=[protect_sensitive_files]),
                    HookMatcher(matcher="Bash", hooks=[block_dangerous_commands]),
                ],
                "PostToolUse": [
                    HookMatcher(hooks=[audit_logger]),
                ],
            },
        ),
    ):
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if hasattr(block, "text"):
                    print(block.text)
        elif isinstance(message, ResultMessage):
            print(f"\n[Done: {message.subtype}]")

    # Show audit log
    print("\n--- Audit Log ---")
    try:
        with open(AUDIT_LOG) as f:
            print(f.read())
    except FileNotFoundError:
        print("(no audit entries)")


if __name__ == "__main__":
    asyncio.run(main())
