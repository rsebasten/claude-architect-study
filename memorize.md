# Memorize — Claude Certified Architect Foundations

## Hooks vs. forks

### Hooks
A **hook** is configured code or an action that runs at a defined lifecycle point.

Typical uses:
- Inspect or block an action before a tool executes.
- Run a formatter after a file is written.
- Validate or enforce a condition after a command or other event.

**Mental model:** a hook controls or reacts to an action in the execution lifecycle.

### Forks
A **fork** creates an independent branch of work from an existing session or context.

Typical uses:
- Explore two competing implementation or refactoring strategies from the same analysis baseline.
- Keep each exploration isolated so the branches do not contaminate one another.
- Preserve the original investigation while comparing alternatives.

**Mental model:** a fork branches the work into independent explorations.

### Exam distinction
- **Hook = control an action.**
- **Fork = branch the work.**

If the question is about *when code runs, validating an action, or enforcing behavior around tool execution*, think **hook**.

If the question is about *parallel alternatives, independent explorations, or sharing a common starting context without cross-contamination*, think **fork**.

## Configuration enforcement: `allowed-tools` vs. prompt instructions

A skill's `allowed-tools` frontmatter is the configuration-level mechanism for restricting which tools that skill may use. Prompt wording that merely asks Claude to avoid a tool is an instruction, not the same kind of enforcement.

**Exam distinction:** when asked how to enforce a tool restriction for a skill, look for `allowed-tools` in the skill's `SKILL.md` frontmatter (and apply the specified exclusions). Do not confuse this with a general instruction in the skill body.

## Claude Code configuration: settings and standards

- **`.claude/settings.json` = permissions and tool settings.** It carries configuration such as tool permissions/restrictions; it is not the place for standards prose.
- **Project-root `CLAUDE.md` = shared project/team instructions and standards.** Check it into the repository so teammates receive it through version control.
- **`~/.claude/CLAUDE.md` = personal user-level instructions.** These apply only to that user and do not travel with the repository.
- **`.claude/rules/` = modular, topic-specific project standards.** Split large standards into focused files (for example, `testing.md`, `api-conventions.md`, and `deployment.md`). Use YAML path-scoping where rules should apply only to matching files.

**Verification:** use `/memory` to check which memory/instruction files the current session loaded.

**Exam trap:** putting team standards in your personal `~/.claude/CLAUDE.md` does not make them available to teammates. Put shared standards in the project repository.

## Path-scoped rules: load testing instructions only for test files

Use YAML `paths` frontmatter in a rule file to scope when its instructions apply. A testing rule can live at `.claude/rules/testing.md` and target the project's test-file paths.

### Example project structure

```text
my-project/
├── CLAUDE.md
├── .claude/
│   ├── settings.json
│   └── rules/
│       ├── testing.md
│       ├── api-conventions.md
│       ├── deployment.md
│       └── code-style.md
├── src/
│   ├── api/
│   └── services/
└── tests/
    ├── unit/
    ├── integration/
    └── e2e/
```

### Example: `.claude/rules/testing.md`

```markdown
---
paths:
  - "tests/**/*.ts"
  - "tests/**/*.tsx"
  - "**/*.test.ts"
  - "**/*.test.tsx"
  - "**/*.spec.ts"
  - "**/*.spec.tsx"
---

# Testing Standards

## General
- Write tests for all new functionality.
- Follow the existing test framework and project conventions.
- Keep tests deterministic and independent.

## Unit Tests
- Test individual functions and components.
- Cover normal, boundary, and error cases.
- Mock external dependencies where appropriate.

## Integration Tests
- Verify interactions between modules.
- Test database and API integration boundaries.

## Test Quality
- Use descriptive test names.
- Avoid unnecessary duplication.
- Do not weaken assertions just to make tests pass.
```

The glob patterns must match the repository's actual test directory and naming conventions. Adjust them for the project's layout and languages.

### Keep the root `CLAUDE.md` concise

Put general project-wide instructions in the root `CLAUDE.md`, and point to the focused rule files for specialized guidance. For example:

```markdown
# Project Instructions

## Architecture
- Follow the architecture and module structure established in the codebase.

## Coding Standards
- Follow conventions established in the codebase.

## Testing
- Testing-specific instructions are in `.claude/rules/testing.md`.
```

### When path-scoped rules load

- Rules **without** `paths` frontmatter are loaded at session startup.
- Rules **with** `paths` frontmatter are loaded when Claude accesses a file matching one of the specified patterns (for example, through Read, Write, or Edit).
- Example: accessing `src/api/users.ts` does not match the testing patterns above.
- Example: accessing `tests/unit/users.test.ts` matches and loads the testing rule.
- Example: accessing `src/services/payment.test.ts` matches `**/*.test.ts`, even though it is outside the `tests/` directory.

**Verification:** start Claude Code, have it access a matching test file, then run `/memory` to inspect which memory and instruction files the session loaded.

**Exam memory aid:**
- No `paths` frontmatter → load at startup.
- Has `paths` frontmatter → load on demand when a matching file is accessed.
- `/memory` → inspect which memory/instruction files the current session loaded.

## Context degradation: `/compact`, `/memory`, `/rewind`, and `/rules`

- **`/compact`** compacts accumulated conversation context into a summary so an extended session can continue with less context bloat.
- **`/memory`** manages or diagnoses memory files; it does not clean up conversation bloat.
- **`/rewind`** rolls back to a checkpoint, discarding discoveries made since that point along with unwanted output.
- **`/rules`** does not address accumulated conversation context.

**Exam distinction:** when the session is still needed but context is bloated with verbose discovery output, use **`/compact`**.

## Incremental codebase exploration: Grep first, then Read

When investigating an unfamiliar or legacy module, do not read dozens of files upfront. Use an incremental search-and-trace workflow:

1. **Grep first** to find relevant entry points, identifiers, imports, routes, and references.
2. **Read selectively** to inspect the most relevant files found by those searches.
3. **Trace the flow** from the entry point into the functions and modules it calls.
4. Use additional targeted Grep searches when you encounter an unfamiliar function or dependency.
5. Read further files only when needed to complete the trace.

**Tool distinction:**
- **Grep** searches file contents for patterns such as identifiers, error strings, and imports.
- **Read** inspects the contents of selected files.
- (Related distinction: **Glob** matches file paths and names; it does not search file contents.)

**Exam memory aid:** Grep finds *where to look*; Read investigates *what the code does*. Search first, then read narrowly. Spend context on relevant files rather than loading the repository broadly.

### Python example using the Claude Agent SDK

This illustrative example directs an agent to use only Grep and Read and to explore a billing module incrementally.

```python
import asyncio
from claude_agent_sdk import ClaudeAgentOptions, query


async def understand_billing_module():
    options = ClaudeAgentOptions(
        allowed_tools=["Grep", "Read"],
        max_turns=12,
    )

    prompt = """
    Explain how the billing module works.

    Follow an incremental code-exploration strategy:

    1. Start with Grep to locate relevant entry points, identifiers,
       imports, routes, and references to billing operations.
    2. Read only the most relevant files identified by those searches.
    3. Trace the execution flow from the entry point into the
       functions and modules it calls.
    4. Use additional targeted Grep searches when you encounter
       an unfamiliar function or dependency.
    5. Read further files only when needed to complete the trace.

    Do not read the entire repository or dozens of files upfront.

    In your final answer, explain:
    - The main entry point
    - The sequence of functions involved
    - Important dependencies
    - Where billing decisions are made

    Cite file paths and relevant line numbers where possible.
    If you cannot verify something from the code, say so.
    """

    async for message in query(
        prompt=prompt,
        options=options,
    ):
        for block in getattr(message, "content", []):
            if getattr(block, "type", None) == "text":
                print(block.text)


if __name__ == "__main__":
    asyncio.run(understand_billing_module())
```

**Code notes:**
- `allowed_tools=["Grep", "Read"]` limits the agent to the two tools needed for this exploration.
- `max_turns=12` is a safety limit, not the exploration strategy itself.
- `query()` starts the agentic run; the SDK manages the model/tool execution cycle.
- The prompt directs the agent to search, inspect, trace, and repeat rather than reading everything upfront.

*Illustrative SDK implementation; verify imports and SDK API against the installed version before running.*

## Research Agent

Define the subagents - Web Search and doc search and synthesis
Contains agent definition, prompt, Return instructions,tools like Read, WebSearch,WebFetch part of Claude SDK
and maxTurns

Make sure the coordinator does not do the web Search (it's a subagent task). It is in the pre tool use hook to check the agent being called has agent id and only subagents has agent id and it is the same agent id

Only tool available for coordinator is Task

I print the results log in the posttoolhook

The agent loops until [SUBAGENT STOP REASON: None] and maxturns not reached and still work needs to be done

It is stopped when Stop reason: end_turn and everything goes to synthesis subagent for summarization and the results is shown by the coordinator

Can be stopped if we had max_budget_usd limitation using

and also for message errors
and also for ESCALATE_STOP_REASONS (Max tokens,Refusal)

```python
coordinator_options = ClaudeAgentOptions(
    model=MODEL,
    max_turns=20,
    max_budget_usd=1.00,  # Maximum estimated spend: $1
    # Keep your other settings...
)

if message.subtype == "error_max_budget_usd":
    print("Budget limit reached!")
elif message.subtype == "error_max_turns":
    print("Maximum turns reached!")

if message.stop_reason in ESCALATE_STOP_REASONS:
    raise RuntimeError(
        f"Execution incomplete: {message.stop_reason}"
    )
elif isinstance(message, ResultMessage):
    print("Subtype:", message.subtype)
    print("Is error:", message.is_error)
    print("Errors:", message.errors)
```

Example terminal result:
```text
Subtype: error_max_turns
Is error: True
Errors: ['Maximum turns exceeded']
```

### Exception meanings

| Exception | Meaning |
|---|---|
| `asyncio.TimeoutError` | Your Python-level timeout expired |
| `CLIConnectionError` | Cannot connect to Claude Code CLI |
| `TransportError` | Network connection dropped or stalled |
| `ResultError` | SDK reported a terminal execution error |
| `ProcessError` | Claude CLI process failed |

System prompt is in the coordinator

## Forking

```python
# Now fork the original session.
async for message in query(
    prompt=(
        "Explore the security risks of AI agents "
        "in enterprise software development."
    ),
    options=ClaudeAgentOptions(
        model="claude-sonnet-4-6",
        resume=original_session_id,
        fork_session=True,
    ),
):
    ...
```

## Refund Hook

```python
options = ClaudeAgentOptions(
    model=MODEL,
    agents=AGENTS,
    hooks={
        "PreToolUse": [
            HookMatcher(
                matcher="issue_refund",
                hooks=[enforce_refund_limit]
            )
        ]
    }
)

async def enforce_refund_limit(
    input_data,
    tool_use_id,
    context
):
    amount = float(
        input_data["tool_input"].get("amount", 0)
    )

    if amount <= 0:
        return {
            "hookSpecificOutput": {
                "hookEventName": input_data["hook_event_name"],
                "permissionDecision": "deny",
                "permissionDecisionReason": "Refund amount must be positive."
            }
        }

    if amount > REFUND_LIMIT:
        return {
            "hookSpecificOutput": {
                "hookEventName": input_data["hook_event_name"],
                "permissionDecision": "deny",
                "permissionDecisionReason": (
                    "Refunds above $100 require manager approval."
                )
            }
        }

    return {}
```

The `issue_refund` tool is your custom business logic. Before the refund subagent can execute that tool, the PreToolUse hook gets an opportunity to inspect and approve or deny the call.
