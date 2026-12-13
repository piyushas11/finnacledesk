"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time

from google.genai import types
from langgraph.graph import StateGraph, START, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


async def model_step(state: dict) -> dict:
    """Call the AI model with the conversation so far. Update state with the result."""
    result = await call_model(state["conversation"], state["tools"])
    
    # Append the model's reply to the conversation (Gemini needs its own Content back)
    state["conversation"].append(result["content"])
    
    # If the model gave a text reply, store it
    if result["text"]:
        state["reply"] = result["text"]
    
    # Record this AI call in the steps
    state["steps"].append(ai_step(state["ai_calls"] + 1, result))
    
    # Increment the AI call counter
    state["ai_calls"] += 1
    
    # Add up the tokens
    state["input_tokens"] += result["usage_metadata"]["input_tokens"]
    state["output_tokens"] += result["usage_metadata"]["output_tokens"]
    state["total_tokens"] += result["usage_metadata"]["total_tokens"]
    
    # Store the tool calls the model requested (if any)
    state["tool_calls"] = result["tool_calls"]
    
    return state


async def call_tools_node(state: dict) -> dict:
    """Call each tool the model requested. Update state with the results."""
    calls_and_results = []
    
    for call in state["tool_calls"]:
        start = time.time()
        try:
            # Call the tool with the asker's ID in _meta
            result = await call_tool(state["session"], call.name, call.args, state["asker_id"])
        except Exception as e:
            # If the tool fails, store the error
            result = e
        
        seconds = round(time.time() - start, 2)
        
        # Record this tool call in the steps
        state["steps"].append(tool_step(call.name, result, seconds))
        
        # Store the tool result
        state["tool_results"].append({"name": call.name, "data": result})
        
        # Collect for the tool_reply message
        calls_and_results.append((call, result))
    
    # Append the tool results as a message for the model
    state["conversation"].append(tool_reply(calls_and_results))
    
    # Clear the tool calls list
    state["tool_calls"] = []
    
    return state


def should_continue(state: dict) -> str:
    """Decide where to go next: to tools, or end the conversation."""
    # If the model asked for tools and we haven't hit the limit, go to tools
    if len(state.get("tool_calls", [])) > 0 and state["ai_calls"] < MAX_AI_CALLS:
        return "tools"
    # Otherwise, end the conversation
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
    # Get the MCP server's tools
    tools = await list_tools(session)
    
    # Initialize state
    # State dict keys:
    # - conversation: list of types.Content (the messages back and forth)
    # - tools: list of dicts from list_tools()
    # - asker_id: str (who is asking)
    # - session: ClientSession (needed to call tools)
    # - reply: str (the final text answer)
    # - steps: list of dicts (ai_step and tool_step results)
    # - ai_calls: int (how many times we've called the model)
    # - input_tokens, output_tokens, total_tokens: int (summed over AI calls)
    # - tool_results: list of {"name": str, "data": any} (what tools returned)
    # - tool_calls: list (tool requests from the last model call)
    state = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "tools": tools,
        "asker_id": asker_id,
        "session": session,
        "reply": "",
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "tool_calls": [],
    }
    
    # Build the graph
    graph = StateGraph(dict)
    
    # Add nodes
    graph.add_node("model", model_step)
    graph.add_node("tools", call_tools_node)
    
    # Set entry point
    graph.add_edge(START, "model")
    
    # Add conditional edge from model
    graph.add_conditional_edges("model", should_continue, {"tools": "tools", END: END})
    
    # Add edge from tools back to model
    graph.add_edge("tools", "model")
    
    # Compile the graph
    app = graph.compile()
    
    # Run the graph
    final_state = await app.ainvoke(state)
    
    # Return the result
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }

