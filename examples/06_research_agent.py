"""06 - Research Agent: Web search and report generation.

Demonstrates WebSearch and Write tools: the agent searches the web
for information on a topic and writes a structured report to a file.

Usage:
    python examples/06_research_agent.py [topic]

Example:
    python examples/06_research_agent.py "Rust vs Go for microservices"
"""

import asyncio
import sys
from claude_agent_sdk import query, ClaudeAgentOptions, AssistantMessage, ResultMessage


async def main():
    topic = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else "Claude Agent SDK use cases"

    print(f"--- Research Agent ---")
    print(f"Topic: {topic}\n")

    async for message in query(
        prompt=(
            f"Research the following topic using web search: '{topic}'. "
            "Gather information from multiple sources, then write a structured "
            "report to sandbox/research_report.md with sections: "
            "Overview, Key Findings, Comparison (if applicable), and Conclusion. "
            "Include source URLs."
        ),
        options=ClaudeAgentOptions(
            allowed_tools=["WebSearch", "WebFetch", "Write", "Read", "Bash"],
            permission_mode="acceptEdits",
            system_prompt=(
                "You are a thorough research analyst. Always cite sources. "
                "Present balanced perspectives. Use markdown formatting."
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
