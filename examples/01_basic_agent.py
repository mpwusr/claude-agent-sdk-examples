"""01 - Basic Agent: Read-only codebase explorer.

Demonstrates the simplest Agent SDK usage: give Claude read-only tools
and ask it to explore and summarize a directory.

Usage:
    python examples/01_basic_agent.py
"""

import asyncio
from claude_agent_sdk import query, ClaudeAgentOptions, AssistantMessage, ResultMessage


async def main():
    print("--- Basic Agent: Codebase Explorer ---\n")

    async for message in query(
        prompt="List all Python files in this directory and give a one-line summary of each.",
        options=ClaudeAgentOptions(
            allowed_tools=["Read", "Glob", "Grep"],
            permission_mode="bypassPermissions",
        ),
    ):
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if hasattr(block, "text"):
                    print(block.text)
        elif isinstance(message, ResultMessage):
            print(f"\n[Done: {message.subtype}]")


if __name__ == "__main__":
    asyncio.run(main())
