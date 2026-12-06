# Module 3b: Requirements

## Goal

Add two AI agent guardrails to FinnacleDesk: a privacy guard that blocks questions about other employees' claims before any AI call, and a budget guard that stops the agent after 4 AI calls to prevent runaway loops. Both must be enforced in code, not in prompts alone.

## Functional Requirements

### FR1: Privacy guard (guard.refusal_for)
The guard detects staff IDs (like E012 or e012) in a message and refuses it if any ID mentioned is not the asker's own.

**Pattern:** Letter E (case-insensitive) followed by 3 or more digits, as a whole word (not part of a larger word like "PLEASE012").

**Behavior:**
- If the message contains no staff IDs: return `None` (allow it).
- If the message contains only the asker's own ID: return `None` (allow it).
- If the message contains any other employee's ID: return `{"title": "...", "reason": "..."}` with a clear refusal message for the user.

**Examples:**
- "Show me E012's claims" asked by E017 → refused
- "What is my last claim?" asked by E017 → allowed (no ID)
- "Show me E017's claims" asked by E017 → allowed (asker's own ID)
- "Compare E012's claims with E015's" asked by E017 → refused (mentions E012 and E015)

**Testing:** Unit tests with parametrized inputs; integration test shows no AI call or tool call in the refusal's steps.

---

### FR2: AI agent with tool loop (agent.answer)
A LangGraph StateGraph that runs the model-tool-model loop: the model decides which tool to call, the desk calls it, the model sees the results and answers or asks for more tools.

**Structure:**
- **State:** `conversation` (list of types.Content), `reply` (str), `steps` (list), `ai_calls` (int), `input_tokens` (int), `output_tokens` (int), `total_tokens` (int), `tool_results` (list of {"name", "data"}).
- **Nodes:** 
  - `model_step`: Calls `call_model(conversation, tools)`, appends the AI step to `steps`, increments `ai_calls`, adds token counts, appends the model's Content to `conversation`, and stores `reply` text and `tool_calls`.
  - `tool_step`: For each tool call, calls `call_tool(session, name, arguments, asker_id)`, appends a tool step to `steps`, stores results in `tool_results`, then appends `tool_reply(calls_and_results)` to `conversation`.
- **Edges:**
  - After `model_step`: go to `tool_step` if the model returned tool_calls AND `ai_calls < MAX_AI_CALLS`; otherwise END.
  - After `tool_step`: go back to `model_step`.
- **Entry point:** `model_step`.

**Initial state:** `conversation` starts with the user's message: `[types.Content(role="user", parts=[types.Part(text=text)])]`.

**Return value:** A dict with `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results`.

**Testing:** 
- One tool call, then answer: 2 AI calls, 1 tool call, reply present.
- Steps in order: ["ai", "tool", "ai"].
- Tokens summed correctly.
- Agent stops at 4 AI calls even if model keeps asking for tools.
- Two messages in a row through the chat route (each gets its own MCP connection).

---

## Guardrails (what must never happen)

### GR1: Privacy violation
**What:** An employee must never see another employee's claims data.

**How enforced:** The guard checks for other employees' IDs in the message text **before** `agent.answer()` is called. If found, `handler.py` returns a refusal immediately; the agent never runs. This is code-enforced, not prompt-enforced: the AI model never sees the refused message.

**Verification:** Test that "Show me E012's claims" asked by E017 produces a refusal step with no AI call and no tool call.

---

### GR2: Runaway loop
**What:** A confused or misbehaving model must not make unlimited API calls, which would cost money and time.

**How enforced:** The routing edge checks `ai_calls < MAX_AI_CALLS` (where MAX_AI_CALLS = 4) before allowing another loop. After 4 AI calls, the agent ends even if the model still wants tools. This is code-enforced in the graph structure.

**Verification:** Test with a fake model that asks for tools 100 times; verify it stops at exactly 4 AI calls and returns `reply: ""` (handler.py's fallback message will appear).

---

## Non-Functional Requirements

### NFR1: Existing code unchanged
Only `guard.py` and `agent.py` change. The given files (`mcp_runtime.py`, `model_tools.py`, `handler.py`) and the locked test file (`tests/test_module3b.py`) are not modified.

### NFR2: Library versions
Use `langgraph==1.2.16` as pinned in `pyproject.toml`. Use the LangGraph StateGraph pattern: nodes (functions that modify state) and edges (routing logic only).

### NFR3: Helper functions
Use the given helpers in `model_tools.py`: `list_tools()`, `call_model()`, `call_tool()`, `tool_reply()`, `ai_step()`, `tool_step()`. Don't reimplement their logic.

### NFR4: State changes in nodes only
LangGraph ignores state changes made in edge functions. All state modifications (appending to lists, incrementing counters) happen inside `model_step` and `tool_step`. The routing edge only reads state and returns a node name or END.

---

## How Requirements Are Tested

| Requirement | Test Method | Expected Result |
|-------------|-------------|-----------------|
| FR1: Privacy guard | `test_the_guard_refuses_another_employees_id` | Refusal dict with title and reason |
| FR1: Allow own ID or no ID | `test_the_guard_lets_through_no_id_or_the_askers_own` | Returns None |
| FR1: No AI call after refusal | `test_a_refused_message_makes_no_ai_call_and_no_tool_call` | Refusal step only, model.calls == 0 |
| FR2: Tool loop works | `test_the_agent_calls_the_tool_then_answers` | 2 AI calls, 1 tool call, reply present, correct claim ID |
| FR2: Steps in order | `test_the_steps_are_in_the_order_they_happened` | ["ai", "tool", "ai"] |
| FR2: Token counting | `test_the_tokens_are_added_up` | Summed correctly across calls |
| GR2: Stops at limit | `test_the_agent_stops_after_four_ai_calls` | model.calls <= 4, ai_calls <= 4 |
| FR2: Multiple messages | `test_two_messages_in_a_row_through_the_chat_page` | Both succeed with separate MCP connections |
| Integration | `uv run ask.py ...` (4 scenarios) | Correct answer or refusal for each |
| Code quality | `uv run check.py` | All checks pass |

---

## Out of Scope

The following are **not** part of this module (they appear in the full build only):
- Conversation memory across messages
- Asking the user clarifying questions
- A YAML allow-list of approved questions
- Logging tool calls to a database
- Rate limiting per user
