# Execution Plan: Module 3b

## Files to Change

### 1. `guard.py`
**What:** Fill in the `refusal_for()` function.

**How:** Use a regular expression to find staff IDs in the message text. The pattern is `\b[Ee]\d{3,4}\b` (word boundary, letter E uppercase or lowercase, 3-4 digits, word boundary). Find all staff IDs in the message. If any match a staff ID other than the asker's (case-insensitive comparison), return `{"title": "Can't access other employees' information", "reason": "I can only show your own expense claims and policies"}`. Otherwise return None.

**Why this order:** The guard is simpler than the agent, and it must work before the agent can be tested end-to-end. Writing it first also lets me verify the refusal logic independently.

### 2. `agent.py`
**What:** Fill in the `answer()` function with a LangGraph StateGraph.

**How:** 
- Define the state as a dict with keys: `conversation` (list of Content objects), `tools` (list from list_tools), `asker_id` (str), `reply` (str), `steps` (list), `ai_calls` (int), `input_tokens`, `output_tokens`, `total_tokens` (ints), `tool_results` (list), `tool_calls` (list from the last model call).
- Create two nodes: `model_step()` calls call_model(), appends its Content to conversation, adds an ai_step(), increments ai_calls, adds up tokens, and stores tool_calls. `tool_step()` calls each tool in tool_calls with call_tool(), collects results, appends a tool_step() for each, appends the tool_reply() Content to conversation, and stores tool_results.
- Create a conditional edge: `should_continue()` checks if tool_calls is non-empty and ai_calls < MAX_AI_CALLS. If true, route to "tools". If false, route to END.
- Build the graph: START → "model" → should_continue → "tools" → "model" or END.
- Compile and run the graph. Return the final state's reply, steps, counts and tool_results.

**Why this order:** The agent depends on the guard being done (the tests run them together), and it's the more complex piece. Writing it second means I can run all tests at once.

## Tests to Write

No new test files. All tests are in `tests/test_module3b.py`, which is locked. I'll run:
1. `uv run pytest tests/test_module3b.py` for unit tests
2. `uv run ask.py` with three different questions for integration tests
3. `uv run check.py` for linting and type checks

## What I Will Not Do

1. **No conversation memory:** The agent starts fresh with each message. Memory is in the full build.
2. **No questions back to the user:** If the model's reply is unclear, the desk doesn't ask for clarification.
3. **No YAML allow-list:** There's no config file of allowed tools; all MCP tools are available.
4. **No extra refusal conditions:** The guard only checks staff IDs, not other privacy rules.
5. **No streaming replies:** The agent returns the full reply at the end, not word by word.

