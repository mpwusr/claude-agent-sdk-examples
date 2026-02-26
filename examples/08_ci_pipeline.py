"""08 - CI Pipeline Agent: Automated test-and-fix loop.

Demonstrates a production-style agent for CI/CD: run tests, analyze
failures, fix the code, and re-run until green. Uses bypassPermissions
mode for unattended execution.

Usage:
    python examples/08_ci_pipeline.py
"""

import asyncio
from claude_agent_sdk import query, ClaudeAgentOptions, AssistantMessage, ResultMessage


async def main():
    print("--- CI Pipeline Agent ---\n")

    async for message in query(
        prompt=(
            "Run the test suite with 'python -m pytest tests/ -v --tb=short'. "
            "If any tests fail:\n"
            "1. Read the failing test and the source code it tests\n"
            "2. Identify the root cause\n"
            "3. Fix the source code (not the tests)\n"
            "4. Re-run the tests to confirm the fix\n"
            "Repeat until all tests pass. If tests already pass, report success."
        ),
        options=ClaudeAgentOptions(
            allowed_tools=["Bash", "Read", "Edit", "Glob", "Grep"],
            permission_mode="bypassPermissions",
            max_turns=20,
            system_prompt=(
                "You are a CI/CD automation agent. Be methodical: read error output "
                "carefully, fix the root cause, and verify the fix. Never modify tests "
                "unless explicitly asked. Keep changes minimal."
            ),
        ),
    ):
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if hasattr(block, "text"):
                    print(block.text)
                elif hasattr(block, "name"):
                    print(f"  [Tool: {block.name}]")
        elif isinstance(message, ResultMessage):
            print(f"\n[Done: {message.subtype}]")


if __name__ == "__main__":
    asyncio.run(main())
