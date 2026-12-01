
"""
Coordinator + three subagents:
- web_research
- document_analysis
- synthesis

Features:
- Live coordinator and subagent output
- Tool execution and result logging
- Task delegation validation
- Coordinator research restrictions
- Execution limits and result reporting

Run:
    python3 downloads_rsebasten/research_agent1.py [document_path ...]
"""

import asyncio
import os
import sys
from pathlib import Path
from pprint import pformat

from claude_agent_sdk import (
    AgentDefinition,
    AssistantMessage,
    ClaudeAgentOptions,
    ClaudeSDKClient,
    HookMatcher,
    ResultMessage,
    TextBlock,
    ToolUseBlock,
)

# --------------------------------------------------
# 1. Authentication configuration
# --------------------------------------------------

sys.path.insert(
    0,
    str(Path(__file__).resolve().parent.parent / "support_agent")
)

from escalation_agent import auth_only_settings  # noqa: E402


# --------------------------------------------------
# 2. Global configuration
# --------------------------------------------------

MODEL = os.environ.get("MODEL", "claude-opus-5-5")

RESEARCH_TOOLS = [
    "WebSearch",
    "WebFetch",
    "Read",
]

MAX_COORDINATOR_TURNS = 10

ESCALATE_STOP_REASONS = (
    "max_tokens",
    "refusal",
)


# --------------------------------------------------
# 3. Define the three subagents
# --------------------------------------------------

AGENTS = {

    "web_research": AgentDefinition(
        description=(
            "Researches a topic using web search "
            "and returns relevant findings and sources."
        ),

        prompt="""
        You are a web research specialist.

        Research the assigned topic.

        Return:
        - Key findings
        - Supporting evidence
        - Source URLs
        - Publication dates where available

        Do not invent sources.
        """,

        tools=["WebSearch", "WebFetch"],

        maxTurns=5,
    ),

    "document_analysis": AgentDefinition(
        description=(
            "Analyzes documents and extracts "
            "relevant facts and evidence."
        ),

        prompt="""
        You are a document analysis specialist.

        Analyze the assigned documents.

        Return:
        - Important facts
        - Relevant quotations
        - Document references
        - Potential limitations

        Do not invent information.
        """,

        tools=["Read"],

        maxTurns=5,
    ),

    "synthesis": AgentDefinition(
        description=(
            "Combines supplied research findings "
            "into a structured report."
        ),

        prompt="""
        You are a research synthesis specialist.

        Use only the findings explicitly provided
        in your task prompt.

        Produce:
        - Executive summary
        - Key findings
        - Evidence and citations
        - Limitations
        - Conclusion

        Preserve source attribution.
        Do not invent citations.
        """,

        tools=[],

        maxTurns=5,
    ),
}


# --------------------------------------------------
# 4. Track subagent invocations
# --------------------------------------------------

# Maps a Task/Agent tool-use ID to its subagent name.
subagent_names = {}


# --------------------------------------------------
# 5. Hook: deny invalid delegation
# --------------------------------------------------

def deny(input_data, reason):

    print(f"\n[HOOK DENIED] {reason}", flush=True)

    return {
        "hookSpecificOutput": {
            "hookEventName": input_data["hook_event_name"],
            "permissionDecision": "deny",
            "permissionDecisionReason": reason,
        }
    }


async def task_hook(input_data, tool_use_id, context):

    agent = input_data["tool_input"].get("subagent_type")

    if agent not in AGENTS:

        return deny(
            input_data,
            f"Unknown subagent: {agent!r}"
        )

    print(
        f"\n[DELEGATION] Coordinator -> {agent}",
        flush=True
    )

    return {}


# --------------------------------------------------
# 6. Hook: prevent coordinator from doing research
# --------------------------------------------------

async def coordinator_cannot_research(
    input_data,
    tool_use_id,
    context
):

    # agent_id exists when a tool call originates
    # inside a subagent.

    if not input_data.get("agent_id"):

        return deny(
            input_data,
            "Coordinator must delegate research to a subagent."
        )

    return {}


# --------------------------------------------------
# 7. Hook: display actual tool results
# --------------------------------------------------

async def log_tool_result(
    input_data,
    tool_use_id,
    context
):

    tool_name = input_data["tool_name"]

    agent_id = input_data.get("agent_id")

    # Limit the printed result size to avoid flooding
    # the terminal with extremely large search results.

    result = pformat(
        input_data.get("tool_response", ""),
        width=100,
        depth=5
    )

    MAX_DISPLAY_CHARS = 8000

    if len(result) > MAX_DISPLAY_CHARS:
        result = (
            result[:MAX_DISPLAY_CHARS]
            + "\n... [output truncated for display]"
        )

    print("\n" + "=" * 65)
    print(f"TOOL COMPLETED: {tool_name}")
    print(f"Subagent ID: {agent_id or 'Coordinator'}")
    print("=" * 65)

    print(result, flush=True)

    return {}


# --------------------------------------------------
# 8. Display assistant messages
# --------------------------------------------------

def display_assistant_message(message):

    parent_id = message.parent_tool_use_id

    if parent_id:

        agent_name = subagent_names.get(
            parent_id,
            f"Subagent invocation {parent_id}"
        )

        print("\n" + "=" * 65)
        print(f"SUBAGENT: {agent_name}")
        print("=" * 65)

    else:

        print("\n" + "=" * 65)
        print("COORDINATOR")
        print("=" * 65)

    for block in message.content:

        # Display Claude's text.

        if isinstance(block, TextBlock):

            print(block.text, flush=True)

        # Display tool calls and identify subagents.

        elif isinstance(block, ToolUseBlock):

            if block.name in ("Task", "Agent"):

                agent_name = block.input.get(
                    "subagent_type",
                    "unknown"
                )

                subagent_names[block.id] = agent_name

                print(
                    f"\n[STARTING SUBAGENT: {agent_name}]",
                    flush=True
                )

            else:

                print(
                    f"\n[TOOL CALL: {block.name}]",
                    flush=True
                )


# --------------------------------------------------
# 9. Main coordinator execution
# --------------------------------------------------

async def run_research(documents: list[Path]):

    print("\nStarting research coordinator...\n")

    # Reset tracking for this execution.

    subagent_names.clear()

    coordinator_options = ClaudeAgentOptions(

        model=MODEL,

        system_prompt="""
        You are a research coordinator.

        Responsibilities:

        1. Delegate web research to web_research.
        2. Delegate document analysis to document_analysis
           only when the user supplies documents.
        3. Pass research findings explicitly to synthesis.
        4. Produce a comprehensive report with source attribution.

        Use the Task tool to delegate work.

        Do not invent findings or citations.
        """,

        # Tools available to the coordinator.
        tools=[
            "Task",
            *RESEARCH_TOOLS,
        ],

        allowed_tools=[
            "Task",
            *RESEARCH_TOOLS,
        ],

        # Register subagents.
        agents=AGENTS,

        # Execution limits.
        max_turns=MAX_COORDINATOR_TURNS,

        # Stream message events.
        include_partial_messages=True,

        # Prevent project/user settings from being loaded.
        setting_sources=[],

        settings=auth_only_settings(),

        # Register hooks.
        hooks={

            "PreToolUse": [

                HookMatcher(
                    matcher="Task|Agent",
                    hooks=[task_hook]
                ),

                HookMatcher(
                    matcher="|".join(RESEARCH_TOOLS),
                    hooks=[coordinator_cannot_research]
                ),
            ],

            "PostToolUse": [

                HookMatcher(
                    matcher="|".join(RESEARCH_TOOLS),
                    hooks=[log_tool_result]
                ),
            ],
        },
    )

    # --------------------------------------------------
    # 10. Connect to Claude
    # --------------------------------------------------

    async with ClaudeSDKClient(
        options=coordinator_options
    ) as client:

        # --------------------------------------------------
        # 11. Submit research request
        # --------------------------------------------------

        if documents:
            document_request = (
                "Documents supplied (absolute paths): "
                + ", ".join(str(doc) for doc in documents)
                + ". Delegate document analysis to document_analysis "
                "and pass each path explicitly in the Task prompt."
            )
        else:
            document_request = "No documents were supplied."

        await client.query(
            f"""
            Research the impact of AI agents
            on enterprise software development.

            {document_request}

            Delegate independent research tasks
            to the appropriate subagents.

            Pass the collected findings explicitly
            to the synthesis subagent.

            Produce a structured research report
            with citations and limitations.
            """
        )

        # --------------------------------------------------
        # 12. Receive coordinator and subagent messages
        # --------------------------------------------------

        async for message in client.receive_response():

            if isinstance(message, AssistantMessage):

                display_assistant_message(message)

                if message.parent_tool_use_id:

                    print(
                        f"\n[SUBAGENT STOP REASON: "
                        f"{message.stop_reason}]",
                        flush=True
                    )

            elif isinstance(message, ResultMessage):

                print("\n" + "=" * 65)
                print("FINAL EXECUTION RESULT")
                print("=" * 65)

                print("Subtype:", message.subtype)
                print("Stop reason:", message.stop_reason)
                print("Turns:", message.num_turns)

                if message.total_cost_usd is not None:

                    print(
                        f"Cost: ${message.total_cost_usd:.4f}"
                    )

                if message.is_error:

                    print("Errors:", message.errors)

                    raise RuntimeError(
                        "Research execution failed."
                    )

                if message.stop_reason in ESCALATE_STOP_REASONS:

                    raise RuntimeError(
                        f"Execution incomplete: "
                        f"{message.stop_reason}"
                    )

                print("\nResearch completed successfully.")


# --------------------------------------------------
# 13. Application entry point
# --------------------------------------------------

if __name__ == "__main__":

    documents = [Path(arg).expanduser().resolve() for arg in sys.argv[1:]]

    missing = [str(doc) for doc in documents if not doc.is_file()]

    if missing:

        raise SystemExit(f"Document not found: {', '.join(missing)}")

    try:

        asyncio.run(run_research(documents))

    except KeyboardInterrupt:

        print("\nResearch interrupted by user.")

    except Exception as exc:

        print(f"\nResearch failed: {exc}")

        raise
                                                 