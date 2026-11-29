# CCAR-F Personalized Practice & Recall — Supplemental

**Created:** 2026-11-29  
**Status:** Supplemental study material; not part of the authoritative 88-question bank.  
**Basis:** The uploaded *Claude Certified Architect – Foundations (CCAR-F), Practice Exam Question Set, Version 2* by Matthew Purcell (60 original questions across six scenarios and five blueprint domains; domain blueprint on PDF p. 2; answer rationales on PDF pp. 21–29), plus the learner's recorded missed-question and retry history from `SRC-CCA-GUIDE`.

> **Question provenance:** The questions below are newly authored practice items, not verbatim questions from the PDF or the official Anthropic guide. They are intentionally kept separate from the source-question cache and official attempt counts. The PDF itself states that its questions are independent practice items, not live exam content.

## 1. Learner mistake history

### First retry of the 26 previously missed guide questions

- Result: **21/26 correct (80.8%)**.
- Missed again on the first retry: `PRACTICE-Q12`, `PRACTICE-Q18`, `PRACTICE-Q28`, `PRACTICE-Q52`, and `PRACTICE-Q53`.
- The retry of `PRACTICE-Q10` initially had a display mismatch; the source was rechecked and the submitted answer A matches the actual source question's correct answer. It is counted as correct.
- The learner then repeated the five missed questions and answered **5/5 correctly**.

| Source question | First retry answer | Correct answer | Second review | Retention point |
|---|---:|---:|---:|---|
| PRACTICE-Q12 | C | D | D — correct | A timeout is an access failure; zero results is a valid empty result. |
| PRACTICE-Q18 | D | B | B — correct | Batch is asynchronous; it cannot pause for a tool, return its result, and resume the same iterative workflow. |
| PRACTICE-Q28 | B | A | A — correct | Put rationale and confidence inside each finding; do not filter findings when the constraint says all must remain visible. |
| PRACTICE-Q52 | D | A | A — correct | Use a self-critique/evaluator stage to check each case-specific draft for missing context. |
| PRACTICE-Q53 | C | D | D — correct | Ask Claude to request independent tools together in one response; avoid unnecessary sequential tool turns. |

### Memorization cues

1. **Timeout ≠ empty result.** Timeout means access failed and may be retryable. Empty results mean the query succeeded and found no matches.
2. **Batch ≠ interactive.** Batch is for latency-tolerant, non-blocking work. Synchronous request/response is required when Claude must call a tool, receive the result, and continue reasoning.
3. **Do not hide findings to reduce triage cost when all findings must remain visible.** Include concise rationale and calibrated confidence in each finding.
4. **Variable omissions need per-response evaluation.** Self-critique checks the actual draft against criteria; a few fixed examples may not cover every case.
5. **Parallelize independent tool calls.** Instruct Claude to request related independent tools in the same turn; composite tools are not the default fix for a prompt-level sequencing problem.

## 2. New supplemental practice questions

These are original questions derived from the concepts and exam style in the uploaded practice set. Each has one best answer. Try the questions before reading the answer key in section 3.

### Q1 — Agentic orchestration

A coordinator needs pricing data and inventory data for the same product. The two services are independent, and neither result changes the parameters of the other call. The coordinator currently calls the pricing tool, waits, and then calls inventory. What is the best way to reduce latency?

A. Emit both independent tool calls in the same assistant response.  
B. Ask the pricing tool to call the inventory tool after it completes.  
C. Increase the coordinator's maximum output tokens.  
D. Combine both services into one tool even though their ownership and failure modes differ.

### Q2 — Agentic orchestration and context isolation

A research subagent finds five useful sources. The synthesis subagent receives only the instruction “write the report from the research” and produces generic content. What is the most direct correction?

A. Increase the synthesis model tier.  
B. Explicitly pass the findings and source metadata in the synthesis subagent's input.  
C. Give the synthesis agent the same tools as the search agent.  
D. Ask the coordinator to summarize the report after synthesis.

### Q3 — Tool and MCP error semantics

An MCP tool cannot reach its backing service because of a temporary network outage. It returns the text “Service unavailable” as an ordinary successful tool result. The agent treats that text as business data. What should the tool do?

A. Prefix the text with “IMPORTANT ERROR”.  
B. Return a normal result with an empty data object.  
C. Signal the failure through the MCP error mechanism (for example, `isError`) and provide useful error details.  
D. Drop the connection without returning a result.

### Q4 — Tool design

A single `document_action` tool supports extraction, summarization, and verification through a `mode` parameter. The agent frequently selects the wrong mode. What redesign most directly reduces the ambiguity?

A. Add more modes to cover edge cases.  
B. Split it into purpose-specific tools with distinct names, descriptions, and input contracts.  
C. Keep the tool unchanged and increase the system prompt length.  
D. Have the agent call the tool twice to compare modes.

### Q5 — Claude Code configuration

A team wants coding standards loaded for every project session, while a multi-step database migration workflow should load only when explicitly invoked. Which placement is most appropriate?

A. Put both in the user's home-level configuration.  
B. Put both in the project `CLAUDE.md`.  
C. Put universal standards in project `CLAUDE.md`; package the migration workflow as an on-demand skill.  
D. Put standards in a slash command and migration steps in an environment variable.

### Q6 — Batch versus synchronous execution

A CI reviewer must inspect a changed file, request an imported file, inspect that result, and then request a test file before deciding whether to post a finding. Which execution model fits this interactive loop?

A. Message Batches, because they support arbitrary pauses for tool execution.  
B. Synchronous API requests with the application executing each tool call and sending results back in subsequent requests.  
C. A nightly batch job, because the number of tool calls is not known in advance.  
D. A single batch request containing tool definitions; the API executes the tools automatically.

### Q7 — Prompt engineering and precision

A code reviewer still reports many accepted project conventions as defects. The prompt says “be conservative,” but does not define the boundary between acceptable patterns and reportable bugs. What is the strongest improvement?

A. Repeat “be conservative” several times.  
B. Add explicit report/skip criteria and targeted contrasting examples of accepted patterns versus genuine defects.  
C. Lower temperature and leave the prompt unchanged.  
D. Ask the model to assign a confidence score and suppress all findings below 90%.

### Q8 — Structured output

A document extraction tool must always return one of several schemas, selected according to document type. A conversational answer is never acceptable, but the correct schema is not known before the model examines the document. Which tool-choice behavior best fits?

A. `auto`, because it guarantees a tool call when the prompt is strong enough.  
B. Force one named tool for every document.  
C. `any`, requiring a tool call while allowing the model to choose among the available tools.  
D. Omit tool choice and validate whether the response happens to be JSON.

### Q9 — Context management

A long support conversation is summarized repeatedly. Exact order numbers and refund amounts are lost, while large tool responses also consume unnecessary context. Which paired design is strongest?

A. Increase the context window and preserve all tool output.  
B. Extract exact transactional facts into a persistent case-facts block and trim tool results to the fields relevant to the current issue.  
C. Summarize after every turn and rely on the summary to preserve exact numbers.  
D. Ask the model to remember all numbers without storing them separately.

### Q10 — Context retrieval

An assistant must answer questions about a specific decision made several months ago. A compact rolling summary preserves the broad topic but not the exact decision or supporting exchange. What addition best addresses the retrieval need?

A. Increase the frequency of rolling summaries.  
B. Use semantic retrieval over stored conversation exchanges and return the relevant passages to the current context.  
C. Keep only the last ten messages.  
D. Add a longer system prompt describing the importance of memory.

## 3. Answer key and rationales

| Question | Answer | Rationale |
|---|---:|---|
| Q1 | A | Independent tool calls can be requested together and executed concurrently. Serial calls add avoidable latency; combining services changes the architecture unnecessarily. |
| Q2 | B | Subagents have isolated context. Findings and provenance must be explicitly handed off; a stronger model cannot synthesize evidence it never received. |
| Q3 | C | Protocol-level error signaling distinguishes tool failure from successful content. Error text in a normal result can be mistaken for data. |
| Q4 | B | Purpose-specific tool contracts make the choice explicit. A mode parameter hides another decision inside an already ambiguous tool. |
| Q5 | C | Always-relevant project standards belong in project context; an occasional multi-step workflow belongs in an on-demand skill. |
| Q6 | B | The workflow needs interactive tool round trips. Batch is asynchronous and does not support pausing a request to execute a tool and resume the model's reasoning. |
| Q7 | B | Operational criteria define what to report and skip; contrasting examples teach difficult boundaries. Vague conservatism and uncalibrated self-confidence are weak controls. |
| Q8 | C | `any` requires a tool call while leaving the model free to select the correct schema-specific tool. `auto` permits a text response. |
| Q9 | B | The case-facts block protects precision from lossy summarization, while tool-result trimming prevents irrelevant fields from bloating context. |
| Q10 | B | Semantic retrieval can recover specific prior exchanges on demand; repeated summaries compress details and rolling windows discard older material. |

## 4. Active recall drill

Answer these from memory without looking above:

- What is the operational difference between a timeout and a successful query returning zero matches?
- Why can a Batch API workflow not support an iterative tool-use loop?
- What information should accompany a code-review finding when developers must triage quickly?
- Why does a variable, case-specific omission call for self-critique rather than only fixed few-shot examples?
- How do you reduce sequential tool loops when two independent tools are both needed?
- What is the difference between `tool_choice: any` and `tool_choice: auto`?
- Which facts should be kept outside lossy conversation summaries?

## 5. Suggested spaced review

- **Today:** Complete Q1–Q10 closed-book; explain why each distractor is weaker.
- **Tomorrow:** Re-answer the five previously missed source questions (Q12, Q18, Q28, Q52, Q53) without seeing the options first; state the rule before selecting.
- **In 3 days:** Re-answer Q1–Q10 in shuffled order and explain each correct choice in one or two sentences.
- **In 7 days:** Do a mixed timed set across all five domains. Track first-attempt accuracy separately from repeat-attempt accuracy.

**Mastery criterion:** At least 9/10 on the supplemental set, with a correct explanation—not just a guessed letter—for Q3, Q6, Q7, and Q8.
