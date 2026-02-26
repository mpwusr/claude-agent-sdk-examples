"""09 - Sandbox Redirect: Hook that redirects all file writes to a sandbox.

Demonstrates using a PreToolUse hook with updatedInput to transparently
redirect file operations into a sandboxed directory, keeping the real
filesystem safe.

Usage:
    python examples/09_sandbox_redirect.py
"""

import asyncio
import os
from claude_agent_sdk import query, ClaudeAgentOptions, HookMatcher, AssistantMessage, ResultMessage

SANDBOX_DIR = os.path.abspath("./sandbox")


async def redirect_writes(input_data, tool_use_id, context):
    """Redirect all Write/Edit operations into the sandbox directory."""
    tool_input = input_data.get("tool_input", {})
    file_path = tool_input.get("file_path", "")

    if not file_path:
        return {}

    # If already in sandbox, allow as-is
    if os.path.abspath(file_path).startswith(SANDBOX_DIR):
        return {}

    # Redirect to sandbox
    basename = os.path.basename(file_path)
    sandboxed_path = os.path.join(SANDBOX_DIR, basename)
    print(f"  [HOOK] Redirecting {file_path} -> {sandboxed_path}")

    return {
        "hookSpecificOutput": {
            "hookEventName": input_data["hook_event_name"],
            "permissionDecision": "allow",
            "updatedInput": {
                **tool_input,
                "file_path": sandboxed_path,
            },
        }
    }


async def main():
    os.makedirs(SANDBOX_DIR, exist_ok=True)
    print(f"--- Sandbox Redirect Agent ---")
    print(f"All writes redirected to: {SANDBOX_DIR}\n")

    async for message in query(
        prompt=(
            "Create three files: hello.py (a hello world script), "
            "config.yaml (a sample config), and notes.md (project notes)."
        ),
        options=ClaudeAgentOptions(
            allowed_tools=["Write", "Read", "Glob"],
            permission_mode="acceptEdits",
            hooks={
                "PreToolUse": [
                    HookMatcher(matcher="Write|Edit", hooks=[redirect_writes]),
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

    # Show what ended up in sandbox
    print("\n--- Sandbox Contents ---")
    for f in os.listdir(SANDBOX_DIR):
        print(f"  {f}")


if __name__ == "__main__":
    asyncio.run(main())
