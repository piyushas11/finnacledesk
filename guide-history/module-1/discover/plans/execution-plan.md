# Execution Plan - Module 1: The Gemini Call

## Files to Change

### 1. `gemini_client.py`
**What changes:** Fill the body of the `call_gemini(message_text, system_instruction)` function.

**Current state:** The function signature exists with a complete docstring, and it raises `NotImplementedError`. All imports, the `MODEL_NAME` constant, `GeminiAPIError` class, and `@traceable` decorator are already in place.

**What we'll add:**
- An inner function decorated with `@retry` that creates the Gemini client and calls the API
- Duration tracking with `time.time()` before and after the call
- Error handling that catches retry exhaustion and raises `GeminiAPIError`
- Result formatting that maps the response to a dict with `reply`, `usage_metadata`, and `duration`

**Lines affected:** Approximately lines 32-34 (replacing the `raise NotImplementedError` with the implementation, roughly 20-25 lines of code).

**Why only this file:** The module requirements specify that only `gemini_client.py` changes. All other parts (handler, server, UI, tests) are already built and working.

## Tests to Write

**No new test files needed.** The locked test file `tests/test_module1.py` already has 7 tests covering all requirements:
1. Returns the answer text
2. Returns real token counts 
3. Sends question and instruction correctly
4. Reports call duration
5. Retries on failure
6. Gives up after 3 attempts
7. Live test with real Gemini (runs only when `RUN_LIVE=1`)

The tests use a `FakeClient` that stands in for `genai.Client`, so they run without an API key. This lets us verify retry logic and token reporting without making real API calls during test runs.

## Verification Steps

After implementation, we'll verify with:

1. **Unit tests:** `uv run pytest tests/test_module1.py` - all tests pass (live test skipped)
2. **CLI test:** `uv run ask.py "What is FinnacleDesk?" --as E012` - returns a reply with real token counts > 0
3. **Full system check:** `uv run check.py` - all 7 checks pass, including:
   - Environment settings loaded
   - Chat page loads (GET /)
   - Employees endpoint works (GET /api/employees)
   - Chat endpoint works (POST /api/chat)
   - Gemini API responds
   - LangSmith tracing configured
   - Handler function returns reply

## Work Breakdown

This is one unit of work:
- **Task:** Implement `call_gemini()` function body
- **Estimate:** Small change (20-25 lines in one function)
- **Dependencies:** None - all supporting code exists
- **Risk:** Low - clear requirements, locked tests define expected behavior

## What We Will NOT Do

- **Don't change the locked test file** `tests/test_module1.py` - it's given and correct
- **Don't modify handler.py** - it already calls `call_gemini()` and formats the response correctly
- **Don't add retry logging** - not in requirements; can suggest at Finish
- **Don't add input validation** - handler.py already checks for empty messages
- **Don't optimize for client reuse** - requirements show creating a client per call
- **Don't add conversation history** - that's Module 3
- **Don't handle images** - that's Module 2
- **Don't change library versions** in `pyproject.toml` - they're specified as given
- **Don't modify the `@traceable` decorator** - it must stay exactly as is for LangSmith integration
