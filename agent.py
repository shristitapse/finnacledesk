"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State for the agent graph."""
    conversation: list  # list of types.Content
    reply: str
    steps: list
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_calls: list  # temporary storage for routing
    tool_results: list  # list of {"name": str, "data": any}
    # Extra context (not modified, just passed through)
    session: ClientSession
    asker_id: str


async def model_node(state: AgentState) -> AgentState:
    """Call the model and update state with the result."""
    # Get available tools and call the model
    tools = await list_tools(state["session"])
    result = await call_model(state["conversation"], tools)
    
    # Update state
    state["ai_calls"] += 1
    state["input_tokens"] += result["usage_metadata"]["input_tokens"]
    state["output_tokens"] += result["usage_metadata"]["output_tokens"]
    state["total_tokens"] += result["usage_metadata"]["total_tokens"]
    state["steps"].append(ai_step(state["ai_calls"], result))
    state["conversation"].append(result["content"])
    state["reply"] = result["text"]
    state["tool_calls"] = result["tool_calls"]
    
    return state


async def tool_node(state: AgentState) -> AgentState:
    """Call the requested tools and update state with results."""
    calls_and_results = []
    
    for call in state["tool_calls"]:
        start = time.time()
        try:
            result = await call_tool(state["session"], call.name, call.args, state["asker_id"])
            state["tool_results"].append({"name": call.name, "data": result})
        except Exception as e:
            result = e
        
        seconds = round(time.time() - start, 2)
        state["steps"].append(make_tool_step(call.name, result, seconds))
        calls_and_results.append((call, result))
    
    # Add tool results to conversation for the model's next turn
    state["conversation"].append(tool_reply(calls_and_results))
    state["tool_calls"] = []  # clear for next iteration
    
    return state


def should_continue(state: AgentState) -> str:
    """Decide whether to call tools or end. This is routing logic only—no state changes."""
    if state["tool_calls"] and state["ai_calls"] < MAX_AI_CALLS:
        return "tools"
    return END


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Build the graph
    graph = StateGraph(AgentState)
    graph.add_node("model", model_node)
    graph.add_node("tools", tool_node)
    graph.set_entry_point("model")
    graph.add_conditional_edges("model", should_continue, {"tools": "tools", END: END})
    graph.add_edge("tools", "model")
    app = graph.compile()
    
    # Initial state (includes session and asker_id for nodes to access)
    initial_state = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "reply": "",
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_calls": [],
        "tool_results": [],
        "session": session,
        "asker_id": asker_id,
    }
    
    # Run the graph
    final_state = await app.ainvoke(initial_state)
    
    # Return the result in the format handler.py expects
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
