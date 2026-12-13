# Requirements: Module 3b - Guard and Agent

## Goal
Add an AI agent loop to FinnacleDesk: the AI model decides which tool to call, the desk calls it, and the model answers from the tool's result. A guard refuses questions about other employees before the agent runs, so unauthorized requests never reach the AI model.

## Functional Requirements

### FR1: Guard refuses messages about other employees
The guard checks every message for staff IDs before any AI call. A staff ID is defined as the letter E (uppercase or lowercase) followed by three or four digits, as a whole word. If the message names a staff ID other than the asker's own, it returns a refusal. The refusal has a title "Can't access other employees' information" and a reason "I can only show your own expense claims and policies". The check uses word boundaries, so E012 is caught but FILE012 isn't.

**Test:** `guard.refusal_for("Show me E012's claims", "E017")` returns a dict with title and reason. `guard.refusal_for("What is my meal limit?", "E017")` returns None.

### FR2: Guard allows the asker's own ID or no ID
If the message names no staff ID, or only the asker's own ID (case-insensitive match), the guard returns None and the message goes to the agent.

**Test:** `guard.refusal_for("Show me E017's claims", "E017")` returns None. `guard.refusal_for("show me e017's claims", "E017")` returns None.

### FR3: Agent runs a model-tool loop
The agent is a LangGraph StateGraph with two nodes and one conditional edge. The model node calls the AI model with the conversation so far; the tool node calls each tool the model requested. The edge routes from model to tools (if the model asked for tools and fewer than 4 AI calls have been made), from tools back to model, or from model to END (if the model gave a text reply or the limit is reached).

**Test:** When the model asks for one tool then replies, the agent makes 2 AI calls and returns the reply, the steps in order (ai, tool, ai), and the tool results.

### FR4: Agent stops after 4 AI calls
If the model keeps asking for tools and reaches 4 AI calls (MAX_AI_CALLS) without a text reply, the agent stops. It returns an empty reply (""), all the steps collected, and the token counts. The handler will replace the empty reply with FINANCE_TEAM_REPLY.

**Test:** A model that never stops asking for tools is called at most 4 times. The result has `ai_calls <= 4`.

### FR5: Agent returns reply, steps, tokens and tool results
After the loop ends, the agent returns a dict with:
- `reply`: the model's final text answer, or "" if stopped at the limit
- `steps`: the "What I did" lines in the order they happened, made with ai_step() and tool_step()
- `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`: summed over all AI calls
- `tool_results`: a list of dicts, each with `name` (tool name) and `data` (what the tool returned)

**Test:** The returned dict has all five fields. The tokens are summed correctly over 2 AI calls.

## Guardrails

### GR1: No AI call for a refused message
A message that the guard refuses never reaches the AI model. The refusal is checked in handler.py before agent.answer() is called, so the agent never runs. This is enforced in code by handler.py calling guard.refusal_for() first.

**How enforced:** handler.py checks `guard.refusal_for()` and returns a refusal response if it's not None, before calling `agent.answer()`.

**Test:** Send "Show me E012's claims" as E017. The response has a refusal step, model.calls == 0 (the fake model was never called), and no tool step.

### GR2: Maximum 4 AI calls per message
The agent stops after MAX_AI_CALLS (4) AI calls, even if the model hasn't given a final answer. This is enforced in code by the routing edge checking `state["ai_calls"] >= MAX_AI_CALLS` before allowing another model call.

**How enforced:** The conditional edge from the model node checks `len(state.get("tool_calls", [])) > 0 and state["ai_calls"] < MAX_AI_CALLS`. If false, it routes to END.

**Test:** A model that asks for tools 100 times is called at most 4 times. The agent returns after 4 AI calls.

## How Each Requirement Will Be Tested

1. **Guard logic:** Unit tests in test_module3b.py for FR1 and FR2, with various messages and staff IDs.
2. **Agent loop:** Unit test with a fake model that asks for one tool then replies. Check the reply, the steps count and order, and the tool results.
3. **Stop condition:** Unit test with a fake model that never stops. Check that ai_calls <= 4.
4. **Refusal before AI:** Unit test sends a refused message through handler.handle() and checks model.calls == 0.
5. **Integration:** Two messages in a row through the chat page's /api/chat route, ensuring each gets its own MCP session.
6. **Real commands:** `ask.py` with three different questions, checking the reply cites the right rule or claim ID, and that a refused message shows no AI or tool step.
7. **Code quality:** `check.py` runs the project's linter and type checks.

