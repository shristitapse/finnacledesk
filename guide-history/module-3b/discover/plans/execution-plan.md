# Module 3b: Execution Plan

## Overview
Fill two functions in the existing codebase: a synchronous privacy guard and an async AI agent. The work is small and focused: two files change, no new dependencies, no infrastructure changes.

## Files to Change

### 1. guard.py
**What changes:** Implement `refusal_for(text: str, asker_id: str) -> dict | None`

**How:**
- Use regex pattern `\bE\d{3,}\b` with `re.IGNORECASE` to find all staff IDs in the text.
- Extract unique IDs (case-insensitive comparison).
- If any found ID differs from `asker_id.upper()`, return a refusal dict.
- Otherwise return `None`.

**Why this approach:** Regex with word boundaries (`\b`) prevents false matches like "PLEASE012". Case-insensitive matching handles user input variations. The guard is synchronous because it's just a string check—no I/O, no async needed.

**Testing:** Parametrized unit tests cover "E012", "e012", "E013" (refuse), "my claim", "E017" when asker is E017 (allow). Integration test verifies no AI call happens after refusal.

---

### 2. agent.py
**What changes:** Implement `async def answer(session: ClientSession, text: str, asker_id: str) -> dict`

**How:**
- Import LangGraph: `from langgraph.graph import StateGraph, END`
- Import the helpers from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- Define a `TypedDict` for state with: `conversation` (list), `reply` (str), `steps` (list), `ai_calls` (int), `input_tokens` (int), `output_tokens` (int), `total_tokens` (int), `tool_calls` (list), `tool_results` (list)
- Write `model_step(state, session, asker_id)`: calls the model, updates state with AI step, tokens, reply, tool_calls
- Write `tool_step(state, session, asker_id)`: for each tool call, calls the tool, adds tool step, stores results, appends tool_reply to conversation
- Write `should_continue(state)`: returns "tools" if `state["tool_calls"]` is not empty AND `state["ai_calls"] < MAX_AI_CALLS`, else END
- Build the graph: add nodes, add conditional edge from "model" with `should_continue`, add edge from "tools" to "model"
- Compile and invoke with initial state

**Why this approach:** 
- LangGraph's StateGraph pattern separates concerns: nodes modify state, edges route. This keeps logic clear.
- Passing `session` and `asker_id` as extra arguments to nodes (not in state) because the session isn't serializable and the asker doesn't change.
- Storing `tool_calls` temporarily in state so the routing edge can check if tools were requested.
- Using TypedDict for type hints makes the state structure explicit and helps catch bugs.

**Testing:** The locked test file uses a fake model to verify the loop works, stops at 4 calls, tracks tokens, and orders steps correctly. Two messages through the chat route verify MCP connection handling.

---

## Tests to Write

**No new test files needed.** The locked test file `tests/test_module3b.py` covers all requirements. If I want to add extra tests (for example, testing the regex pattern edge cases), I'll create `tests/test_module3b_extra.py`.

---

## What Will Not Be Done

The following are out of scope for this module:
- Conversation history across multiple messages (each call starts fresh)
- Asking the user for clarification when the question is ambiguous
- A YAML allow-list of pre-approved question patterns
- Database logging of tool calls
- Rate limiting or quota enforcement per employee
- Custom error messages for different types of refusals (single generic refusal is enough)

---

## Verification Steps

After implementation:
1. `uv run pytest tests/test_module3b.py` - all tests pass
2. `uv run ask.py "What is my meal limit?" --as E012` - cites FIN-001
3. `uv run ask.py "What is the status of my last claim?" --as E017` - mentions EXP-0033 only
4. `uv run ask.py "Show me E012's claims" --as E017` - refused with no AI/tool steps
5. `uv run check.py` - all checks pass

## Estimated Effort

**Total:** ~60-80 lines of new code across two files.
- `guard.py`: ~15 lines (regex, comparison, return dict or None)
- `agent.py`: ~65 lines (imports, TypedDict, two node functions, routing function, graph setup, invoke)

Low complexity: the helper functions in `model_tools.py` handle the tricky parts (Gemini API, MCP calls, token counting). The agent just orchestrates them in a loop.
