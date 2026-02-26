"""03 - Code Reviewer with Subagents: Multi-agent code review.

Demonstrates the subagent (Task) pattern: a main agent delegates
focused subtasks to specialized child agents.

- security-reviewer: checks for vulnerabilities
- style-reviewer: checks for code style issues

Usage:
    python examples/03_code_reviewer.py
"""

import asyncio
from claude_agent_sdk import (
    query,
    ClaudeAgentOptions,
    AgentDefinition,
    AssistantMessage,
    ResultMessage,
)


async def main():
    print("--- Code Reviewer with Subagents ---\n")

    async for message in query(
        prompt=(
            "Review all Python files in this project. "
            "Use the security-reviewer agent to check for vulnerabilities, "
            "and the style-reviewer agent to check for code quality issues. "
            "Then synthesize both reports into a final summary."
        ),
        options=ClaudeAgentOptions(
            allowed_tools=["Read", "Glob", "Grep", "Task"],
            permission_mode="bypassPermissions",
            agents={
                "security-reviewer": AgentDefinition(
                    description="Security expert that checks code for vulnerabilities.",
                    prompt=(
                        "You are a security auditor. Analyze the provided code for "
                        "OWASP Top 10 vulnerabilities, injection risks, hardcoded secrets, "
                        "and insecure patterns. Return a structured list of findings with "
                        "severity (Critical/High/Medium/Low) and remediation advice."
                    ),
                    tools=["Read", "Glob", "Grep"],
                ),
                "style-reviewer": AgentDefinition(
                    description="Code quality reviewer for style and best practices.",
                    prompt=(
                        "You are a senior developer reviewing code quality. Check for: "
                        "missing type hints, missing docstrings, overly complex functions, "
                        "dead code, naming convention violations, and PEP 8 issues. "
                        "Return a structured list of findings with priority."
                    ),
                    tools=["Read", "Glob", "Grep"],
                ),
            },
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
