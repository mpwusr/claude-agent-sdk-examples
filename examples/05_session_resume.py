"""05 - Session Resume: Multi-turn conversations with memory.

Demonstrates how to capture a session ID from the first query,
then resume it in a second query so Claude retains full context
from the previous exchange.

Usage:
    python examples/05_session_resume.py
"""

import asyncio
from claude_agent_sdk import query, ClaudeAgentOptions, AssistantMessage, ResultMessage


async def main():
    session_id = None

    # --- Turn 1: Read and analyze ---
    print("=== Turn 1: Analyze the project ===\n")

    async for message in query(
        prompt="Read the requirements.txt and summarize all the dependencies in this project.",
        options=ClaudeAgentOptions(
            allowed_tools=["Read", "Glob"],
            permission_mode="bypassPermissions",
        ),
    ):
        if hasattr(message, "subtype") and message.subtype == "init":
            session_id = message.session_id
            print(f"  [Session ID: {session_id}]\n")
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if hasattr(block, "text"):
                    print(block.text)
        elif isinstance(message, ResultMessage):
            print(f"\n[Turn 1 Done: {message.subtype}]")

    if not session_id:
        print("ERROR: No session ID captured.")
        return

    # --- Turn 2: Resume with context ---
    print("\n=== Turn 2: Follow-up question (resumed session) ===\n")

    async for message in query(
        prompt=(
            "Based on the dependencies you just analyzed, which ones are related to "
            "AI/ML and which are for web/API? Group them into categories."
        ),
        options=ClaudeAgentOptions(
            resume=session_id,
        ),
    ):
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if hasattr(block, "text"):
                    print(block.text)
        elif isinstance(message, ResultMessage):
            print(f"\n[Turn 2 Done: {message.subtype}]")


if __name__ == "__main__":
    asyncio.run(main())
