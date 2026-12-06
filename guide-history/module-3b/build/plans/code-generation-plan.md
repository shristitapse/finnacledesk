# Module 3b: Code Generation Plan

## Step 1: Implement guard.refusal_for() in guard.py
- [ ] Import `re` module at the top
- [ ] Define the regex pattern `STAFF_ID_PATTERN = re.compile(r'\bE\d{3,}\b', re.IGNORECASE)`
- [ ] In `refusal_for()`, use `STAFF_ID_PATTERN.findall(text)` to extract all staff IDs
- [ ] Convert found IDs to uppercase and deduplicate with a set
- [ ] Check if any found ID differs from `asker_id.upper()`
- [ ] If yes, return `{"title": "Access denied", "reason": "You can only view your own expense claims."}`
- [ ] If no (or no IDs found), return `None`

## Step 2: Set up imports and state structure in agent.py
- [ ] Import `TypedDict` from `typing`
- [ ] Import `StateGraph, END` from `langgraph.graph`
- [ ] Import `ClientSession` from `mcp`
- [ ] Import all helpers from `model_tools`: `list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`
- [ ] Import `types` from `google.genai`
- [ ] Define `AgentState` TypedDict with fields: `conversation` (list), `reply` (str), `steps` (list), `ai_calls` (int), `input_tokens` (int), `output_tokens` (int), `total_tokens` (int), `tool_calls` (list), `tool_results` (list)

## Step 3: Implement model_step() node
- [ ] Define `async def model_step(state: AgentState, session: ClientSession, asker_id: str) -> AgentState`
- [ ] Get tools with `await list_tools(session)`
- [ ] Call the model with `await call_model(state["conversation"], tools)`
- [ ] Increment `state["ai_calls"] += 1`
- [ ] Add token counts: `state["input_tokens"] += result["usage_metadata"]["input_tokens"]` (and output, total)
- [ ] Append `ai_step(state["ai_calls"], result)` to `state["steps"]`
- [ ] Append `result["content"]` to `state["conversation"]`
- [ ] Store `state["reply"] = result["text"]`
- [ ] Store `state["tool_calls"] = result["tool_calls"]`
- [ ] Return the updated state

## Step 4: Implement tool_step() node
- [ ] Define `async def tool_step(state: AgentState, session: ClientSession, asker_id: str) -> AgentState`
- [ ] Create empty list `calls_and_results = []`
- [ ] For each `call` in `state["tool_calls"]`:
  - [ ] Try to call the tool with `result = await call_tool(session, call.name, call.args, asker_id)`
  - [ ] If exception, store the exception as `result`
  - [ ] Append `tool_step(call.name, result, 0.1)` to `state["steps"]`
  - [ ] If result is not an exception, append `{"name": call.name, "data": result}` to `state["tool_results"]`
  - [ ] Append `(call, result)` to `calls_and_results`
- [ ] Append `tool_reply(calls_and_results)` to `state["conversation"]`
- [ ] Clear `state["tool_calls"] = []` for the next iteration
- [ ] Return the updated state

## Step 5: Implement should_continue() routing function
- [ ] Define `def should_continue(state: AgentState) -> str`
- [ ] If `state["tool_calls"]` is not empty AND `state["ai_calls"] < MAX_AI_CALLS`, return `"tools"`
- [ ] Otherwise return `END`

## Step 6: Build and compile the LangGraph StateGraph
- [ ] Create the graph: `graph = StateGraph(AgentState)`
- [ ] Add the model node: `graph.add_node("model", model_step)`
- [ ] Add the tool node: `graph.add_node("tools", tool_step)`
- [ ] Set entry point: `graph.set_entry_point("model")`
- [ ] Add conditional edge from "model": `graph.add_conditional_edges("model", should_continue, {"tools": "tools", END: END})`
- [ ] Add edge from "tools" back to "model": `graph.add_edge("tools", "model")`
- [ ] Compile: `app = graph.compile()`

## Step 7: Implement answer() function
- [ ] In `answer()`, get tools with `await list_tools(session)`
- [ ] Create initial state dict with:
  - [ ] `conversation`: `[types.Content(role="user", parts=[types.Part(text=text)])]`
  - [ ] `reply`: `""`
  - [ ] `steps`: `[]`
  - [ ] `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`: `0`
  - [ ] `tool_calls`: `[]`
  - [ ] `tool_results`: `[]`
- [ ] Invoke the graph with `result = await app.ainvoke(initial_state, {"configurable": {"session": session, "asker_id": asker_id}})`
- [ ] Return dict with: `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results` from the final state

## Step 8: Pass session and asker_id to nodes
- [ ] Modify node signatures to accept `config` parameter: `async def model_step(state: AgentState, config: dict) -> AgentState`
- [ ] Extract from config: `session = config["configurable"]["session"]`, `asker_id = config["configurable"]["asker_id"]`
- [ ] Do the same for `tool_step`

## Step 9: Run tests and fix issues
- [ ] Run `uv run pytest tests/test_module3b.py` and check output
- [ ] Fix any failures (likely state handling or edge routing issues)
- [ ] Run the four ask.py scenarios from success criteria
- [ ] Run `uv run check.py`
- [ ] Fix any remaining issues

## Step 10: Final verification
- [ ] Verify all tests pass
- [ ] Verify all success criteria outputs are correct
- [ ] Review code for clarity and comments
- [ ] Confirm no given files were changed
