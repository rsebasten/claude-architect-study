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
