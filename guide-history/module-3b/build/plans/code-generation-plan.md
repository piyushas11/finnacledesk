# Code Generation Plan: Module 3b

## Step 1: Implement guard.refusal_for()
- [x] Import `re` module at the top of guard.py
- [x] Define the staff ID pattern: `\b[Ee]\d{3,4}\b` (word boundary, E or e, 3-4 digits, word boundary)
- [x] Use `re.findall()` to find all staff IDs in the message text
- [x] Compare each found ID to asker_id (case-insensitive: convert both to uppercase)
- [x] If any ID doesn't match the asker's, return `{"title": "Can't access other employees' information", "reason": "I can only show your own expense claims and policies"}`
- [x] Otherwise return None

## Step 2: Test the guard independently
- [x] Run `uv run pytest tests/test_module3b.py::test_the_guard_refuses_another_employees_id -v`
- [x] Run `uv run pytest tests/test_module3b.py::test_the_guard_lets_through_no_id_or_the_askers_own -v`
- [x] Verify both tests pass before moving to the agent

## Step 3: Import dependencies in agent.py
- [x] Import `TypedDict` from typing (for state documentation)
- [x] Import `StateGraph, START, END` from langgraph.graph
- [x] Import `types` from google.genai
- [x] Import the helper functions from model_tools: `list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`
- [x] Keep the existing `MAX_AI_CALLS = 4`

## Step 4: Define the state structure
- [x] Add a comment documenting the state dict keys and their types:
  - conversation: list of types.Content
  - tools: list of dicts from list_tools()
  - asker_id: str
  - reply: str (the final text answer)
  - steps: list of dicts (ai_step and tool_step results)
  - ai_calls: int
  - input_tokens, output_tokens, total_tokens: int
  - tool_results: list of {"name": str, "data": any}
  - tool_calls: list (tool requests from the last model call)

## Step 5: Implement model_step()
- [x] Define `async def model_step(state: dict) -> dict`
- [x] Call `await call_model(state["conversation"], state["tools"])`
- [x] Append the result's `content` to state["conversation"]
- [x] Extract the text reply if present and store in state["reply"]
- [x] Append `ai_step(state["ai_calls"] + 1, result)` to state["steps"]
- [x] Increment state["ai_calls"] by 1
- [x] Add result's tokens to state["input_tokens"], state["output_tokens"], state["total_tokens"]
- [x] Store result["tool_calls"] in state["tool_calls"]
- [x] Return the updated state dict

## Step 6: Implement call_tools_node()
- [x] Define `async def call_tools_node(state: dict) -> dict`
- [x] Loop through state["tool_calls"]
- [x] For each call, use `await call_tool(state["session"], call.name, call.args, state["asker_id"])`
- [x] Wrap in try/except to catch errors (store the exception as the result)
- [x] Time each call (store start time, calculate seconds after)
- [x] Append `tool_step(call.name, result, seconds)` to state["steps"]
- [x] Append `{"name": call.name, "data": result}` to state["tool_results"]
- [x] Collect all (call, result) pairs
- [x] After the loop, append `tool_reply(calls_and_results)` to state["conversation"]
- [x] Clear state["tool_calls"] (set to empty list)
- [x] Return the updated state dict

## Step 7: Implement should_continue()
- [x] Define `def should_continue(state: dict) -> str`
- [x] Check if `len(state.get("tool_calls", [])) > 0 and state["ai_calls"] < MAX_AI_CALLS`
- [x] If true, return "tools"
- [x] Otherwise return END

## Step 8: Build and compile the graph
- [x] Create `graph = StateGraph(dict)`
- [x] Add nodes: `graph.add_node("model", model_step)` and `graph.add_node("tools", call_tools_node)`
- [x] Set entry point: `graph.add_edge(START, "model")`
- [x] Add conditional edge: `graph.add_conditional_edges("model", should_continue, {"tools": "tools", END: END})`
- [x] Add edge from tools back to model: `graph.add_edge("tools", "model")`
- [x] Compile: `app = graph.compile()`

## Step 9: Initialize state and run the graph
- [x] Call `tools = await list_tools(session)` to get the MCP server's tools
- [x] Initialize state dict with: conversation (user's message), tools, asker_id, reply="", steps=[], ai_calls=0, all token counts=0, tool_results=[], tool_calls=[]
- [x] Store session in state (needed by tool_step to call tools)
- [x] Run: `final_state = await app.ainvoke(state)`
- [x] Return a dict with: reply, steps, ai_calls, input_tokens, output_tokens, total_tokens, tool_results

## Step 10: Run all tests
- [x] Run `uv run pytest tests/test_module3b.py -v`
- [x] Check that all tests pass
- [x] If any fail, review the error, fix the code, and re-run

## Step 11: Run integration tests with ask.py
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify the reply mentions FIN-001
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017`
- [x] Verify the reply mentions EXP-0033 only
- [x] Run `uv run ask.py "Show me E012's claims" --as E017`
- [x] Verify the response is refused with no AI call and no tool call in steps

## Step 12: Run code quality checks
- [x] Run `uv run check.py`
- [x] Verify all checks pass
- [x] Fix any linting or type errors if present

