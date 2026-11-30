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