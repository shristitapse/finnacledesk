# Module 3b: Requirement Verification Questions

Before writing the requirements, I need to clarify a few design choices. Each question has options A to D, plus "Other" for custom answers.

## Question 1: Staff ID pattern matching
When detecting staff IDs in a message, should the guard match only the exact pattern (letter E followed by digits), or should it be more flexible?

**Options:**
A. Match only `E` followed by 3 or more digits (E012, e012, E0123) - **Recommended**  
B. Match `E` followed by exactly 3 digits only (E012, e012)  
C. Match any letter followed by 3 digits (E012, D012, A012)  
D. Match the pattern anywhere in a word (matches "PLEASE012" or "E012x")

**Why A is recommended:** The employee CSV shows IDs like E012, E013, etc. The pattern `E\d{3,}` (case-insensitive) catches the format without accidentally matching unrelated text. It's strict enough to avoid false positives while flexible enough for natural variations.

[Answer]:. Match only `E` followed by 3 or more digits (E012, e012, E0123). The letter E, in capitals or not, followed by three or four digits, as a whole word.

---

## Question 2: Multiple staff IDs in one message
If a message mentions multiple staff IDs (e.g., "Compare E012's claims with E015's claims"), should the guard refuse it?

**Options:**
A. Refuse if **any** mentioned ID is not the asker's - **Recommended**  
B. Refuse only if **all** mentioned IDs are different from the asker's  
C. Refuse only the first non-matching ID found  
D. Count how many are different and refuse if more than half

**Why A is recommended:** The security requirement is that an employee should not access another employee's data. If the message mentions E012 and the asker is E017, that's a privacy violation regardless of what else is mentioned.

[Answer]: Refuse it if any staff ID in the message is not the asker's own.

---

## Question 3: LangGraph state structure
What should the agent's state dictionary contain?

**Options:**
A. Minimal: conversation (list), reply (str), steps (list), usage counters, tool_results (list) - **Recommended**  
B. Add a separate "ai_call_count" field to track the limit  
C. Add fields for each usage metric separately (input_tokens, output_tokens, etc.)  
D. Store the MCP session in state for reference

**Why A is recommended:** The conversation list naturally tracks how many AI calls happened (each model response is one call). The other fields match what handler.py expects. Keeping state minimal reduces bugs.

[Answer]: A. Minimal: conversation (list), reply (str), steps (list), usage counters, tool_results (list)

---

## Question 4: Routing edge logic
After an AI call, when should the agent go to the tool step versus ending?

**Options:**
A. Go to tools if the model returned tool_calls AND ai_calls < MAX_AI_CALLS; otherwise END - **Recommended**  
B. Always go to tools if tool_calls exist, ignore the call limit  
C. Check the call limit first, then check for tool_calls  
D. Use a countdown timer instead of call counting

**Why A is recommended:** Both conditions must be true: (1) the model wants tools, and (2) we haven't hit the limit. If either fails, we end. This prevents infinite loops while still letting the model work normally within budget.

[Answer]: A. Go to tools if the model returned tool_calls AND ai_calls < MAX_AI_CALLS; otherwise END

---

## Question 5: What happens when the agent stops at the limit?
If the agent reaches 4 AI calls and the model still wants tools, what should the reply be?

**Options:**
A. Return empty reply (""); handler.py will show "I couldn't answer that here. Please contact the Finance team." - **Recommended**  
B. Return a custom message like "I ran into a problem. Please contact the Finance team."  
C. Return the last AI response's text even if it's incomplete  
D. Raise an exception to signal the problem

**Why A is recommended:** The module prompt says to return `reply: ""` when stopped at the limit. The handler already has a fallback message (FINANCE_TEAM_REPLY) for empty replies, so this keeps the logic consistent.

[Answer]: A. Return empty reply (""); handler.py will show "I couldn't answer that here. Please contact the Finance team."

---

## Question 6: Steps list ordering
The steps must be in the order they happened. If the agent calls two tools in one turn, how should that appear?

**Options:**
A. One AI step, then one step for each tool call, then the next AI step - **Recommended**  
B. One AI step, one "tools" step combining all tool calls, then the next AI step  
C. Interleave: AI, tool1, tool2, AI (even though tools ran in parallel)  
D. AI steps first, then all tool steps at the end

**Why A is recommended:** The test expects steps in real execution order: the model decides (AI step), then each tool runs (tool step for each), then the model sees results (next AI step). This matches how the agent loop actually works.

[Answer]: A. One AI step, then one step for each tool call, then the next AI step

---

## Assumptions

Based on the existing code and module requirements, I'm assuming:

1. **The guard runs synchronously** (it's a simple regex check, no async needed).
2. **Staff IDs are always uppercase in the CSV** (E012, not e012), but users might type them lowercase, so the guard should be case-insensitive.
3. **The agent is async** because it calls async functions (call_model, call_tool) and receives a ClientSession.
4. **LangGraph 1.2.16** supports StateGraph with nodes and conditional edges as the standard pattern.
5. **The MCP session is passed through nodes** via parameters, not stored in state (it's not serializable).
6. **Tool results go in the state** so handler.py can add citations, but the conversation list (types.Content) is what the model needs.
7. **The first message in conversation** is always the user's question (`types.Content(role="user", parts=[types.Part(text=text)])`).
8. **Gemini's response objects** (types.Content with thought signatures) must be preserved exactly and added to the conversation for the next call, as model_tools.py's docstring says.

Please review the questions and provide your answers. If any assumption is wrong, let me know.
