"""07 - MCP Integration: Browser automation with Playwright.

Demonstrates connecting an MCP server (Playwright) to give the agent
browser automation capabilities.

Prerequisites:
    npm install -g @playwright/mcp@latest

Usage:
    python examples/07_mcp_playwright.py
"""

import asyncio
from claude_agent_sdk import query, ClaudeAgentOptions, AssistantMessage, ResultMessage


async def main():
    print("--- MCP Playwright Agent ---\n")

    async for message in query(
        prompt=(
            "Open https://news.ycombinator.com, read the top 5 stories, "
            "and write a summary of each to sandbox/hn_digest.md."
        ),
        options=ClaudeAgentOptions(
            allowed_tools=["Write", "Read"],
            permission_mode="acceptEdits",
            mcp_servers={
                "playwright": {
                    "command": "npx",
                    "args": ["@playwright/mcp@latest"],
                }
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
