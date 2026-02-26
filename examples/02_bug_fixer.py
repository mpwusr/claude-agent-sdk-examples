"""02 - Bug Fixer Agent: Find and fix bugs automatically.

Creates a sample file with intentional bugs, then runs an agent
that reads, analyzes, and patches the code autonomously.

Usage:
    python examples/02_bug_fixer.py
"""

import asyncio
import os
from claude_agent_sdk import query, ClaudeAgentOptions, AssistantMessage, ResultMessage

SAMPLE_CODE = '''\
def calculate_average(numbers):
    """Return the average of a list of numbers."""
    total = 0
    for num in numbers:
        total += num
    return total / len(numbers)


def get_user_name(user):
    """Return the user's name in uppercase."""
    return user["name"].upper()


def safe_divide(a, b):
    """Divide a by b."""
    return a / b
'''


async def main():
    # Write the buggy sample file
    os.makedirs("sandbox", exist_ok=True)
    sample_path = os.path.join("sandbox", "utils.py")
    with open(sample_path, "w") as f:
        f.write(SAMPLE_CODE)
    print(f"Wrote buggy code to {sample_path}\n")
    print("--- Bug Fixer Agent ---\n")

    async for message in query(
        prompt=(
            f"Review {sample_path} for bugs that would cause crashes with edge-case inputs "
            "(empty lists, None values, zero divisors). Fix every issue you find."
        ),
        options=ClaudeAgentOptions(
            allowed_tools=["Read", "Edit", "Glob"],
            permission_mode="acceptEdits",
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

    # Show the fixed file
    print("\n--- Fixed Code ---")
    with open(sample_path) as f:
        print(f.read())


if __name__ == "__main__":
    asyncio.run(main())
