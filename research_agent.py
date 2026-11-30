import asyncio

from claude_agent_sdk import (
    ClaudeAgentOptions,
    ClaudeSDKClient,
)


async def run_research():
    # Configure the coordinator and its specialized subagents.
    coordinator_options = ClaudeAgentOptions(
        system_prompt="""
        You are a research coordinator.

        Your responsibilities:
        1. Delegate web research to the web research subagent.
        2. Delegate document analysis to the document analysis subagent.
        3. Pass research findings explicitly to the synthesis subagent.
        4. Produce a comprehensive report with source attribution.

        Use the Task tool to delegate work.
        Do not invent findings or citations.
        """,
        # Task must be available for the coordinator to spawn subagents.
        allowed_tools=["Task", "Read", "Write"],
        agents={
            "web_research": {
                "description": (
                    "Researches a topic using web search and returns "
                    "relevant findings and sources."
                ),
                "prompt": """
                You are a web research specialist.

                Research the assigned topic. Return key findings,
                supporting evidence, source URLs, and publication dates
                where available. Do not invent sources.
                """,
                "tools": ["WebSearch", "WebFetch"],
            },
            "document_analysis": {
                "description": (
                    "Analyzes documents and extracts relevant facts "
                    "and evidence."
                ),
                "prompt": """
                You are a document analysis specialist.

                Analyze the assigned documents. Return important facts,
                relevant quotations, document references, and potential
                limitations. Do not invent information.
                """,
                "tools": ["Read"],
            },
            "synthesis": {
                "description": (
                    "Combines supplied research findings into a "
                    "structured report."
                ),
                "prompt": """
                You are a research synthesis specialist.

                Use only the findings explicitly provided in your task
                prompt. Produce an executive summary, key findings,
                evidence and citations, limitations, and conclusion.
                Preserve source attribution. Do not invent citations.
                """,
                "tools": [],
            },
        },
    )

    # Connect to Claude using the configured coordinator.
    async with ClaudeSDKClient(options=coordinator_options) as client:
        await client.query(
            """
            Research the impact of AI agents on enterprise software
            development.

            Delegate independent research tasks to the appropriate
            subagents. Then pass the collected findings explicitly to
            the synthesis subagent.

            Produce a structured research report with citations and
            limitations.
            """
        )

        # Print text returned by the coordinator.
        async for message in client.receive_response():
            if hasattr(message, "content"):
                for block in message.content:
                    if hasattr(block, "text"):
                        print(block.text)


if __name__ == "__main__":
    asyncio.run(run_research())
