# Requirements - Module 1: The Gemini Call

## Goal

Fill the body of `call_gemini(message_text, system_instruction)` in `gemini_client.py` so FinnacleDesk can send employee questions to Google's Gemini API and show the answers with accurate token counts and cost information in LangSmith.

## Functional Requirements

### FR1: Call Gemini API
**What:** Call Google's Gemini API with the employee's question text and a system instruction that sets the assistant's behavior.

**How:** Create a `genai.Client` with the API key from the environment variable `GEMINI_API_KEY`, then call `client.models.generate_content()` with:
- `model=MODEL_NAME` (the constant defined in the file)
- `contents=message_text` (the user's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the desk's persona)

**Test:** `test_it_sends_the_question_and_the_instruction` verifies the call includes the model name, message text, and system instruction in the correct format.

### FR2: Return the reply text
**What:** Extract Gemini's answer from the API response and return it. If the response has no text, return an empty string.

**How:** Read the `.text` attribute from the response object. Return `""` if it's missing or empty.

**Test:** `test_it_returns_the_answer` checks the function returns the reply text from the response.

### FR3: Report real token counts
**What:** Read the actual token counts that Gemini charged for (prompt tokens, response tokens, and total) and return them in the format handler.py expects. These numbers go to LangSmith for cost tracking, so they must be real counts from the API response, never estimated or invented.

**How:** Read from `response.usage_metadata`: `prompt_token_count`, `candidates_token_count`, and `total_token_count`. Map them to a dict with keys `input_tokens`, `output_tokens`, `total_tokens`.

**Test:** `test_it_returns_the_real_token_counts` verifies the returned usage_metadata matches the response's token counts exactly.

### FR4: Retry on failure
**What:** If the API call fails for any reason (network issue, rate limit, server error, busy model), try again. Allow up to 3 attempts total, waiting a little longer between each retry (1 second before the second attempt, 2 seconds before the third).

**How:** Use tenacity's `@retry` decorator on an inner function that makes the API call, with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`. The decorator should retry any exception.

**Test:** `test_a_failure_is_retried` checks that one failure leads to a second successful attempt. `test_it_gives_up_after_three_attempts` verifies the function stops after 3 failed attempts.

### FR5: Raise error after exhausting retries
**What:** If all 3 attempts fail, stop trying and raise a `GeminiAPIError` with a short message describing what happened.

**How:** Wrap the retry logic in a try/except that catches tenacity's `RetryError` and raises `GeminiAPIError("Gemini API unavailable after 3 attempts")`.

**Test:** `test_it_gives_up_after_three_attempts` expects `GeminiAPIError` after 3 failures. handler.py's error handling test shows this exception gets turned into a friendly user message.

### FR6: Measure and return duration
**What:** Track how long the entire call took (including all retries and wait times) and return it in seconds. This shows the real latency the employee experienced.

**How:** Record the start time with `time.time()` at the beginning of the function, then calculate `time.time() - start` before returning. Include this in the returned dict as `duration`.

**Test:** `test_it_reports_how_long_the_call_took` checks the returned duration is a number >= 0.

## Guardrails

### G1: API key security
**What must never happen:** The API key from `.env` must never be printed to logs, written to any file, or included in error messages.

**How the code enforces it:** The key is only read with `os.getenv("GEMINI_API_KEY")` and passed directly to `genai.Client()`. No logging or printing of the key variable. Error messages contain only generic failure descriptions.

**Test:** At Finish stage, run `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` to verify no keys were committed. During development, never print the key variable or log API requests that might contain it.

### G2: Preserve tracing integration
**What must never happen:** The `@traceable` decorator must stay exactly as given, so LangSmith receives the token counts and cost data for every call.

**How the code enforces it:** The `@traceable` decorator remains on `call_gemini()`. The retry logic goes in an inner function, so LangSmith sees one call with the total duration and final token counts. The returned dict includes `usage_metadata` with the token counts in the format LangSmith expects.

**Test:** Manual check that the `@traceable` line hasn't changed. `test_it_returns_the_real_token_counts` verifies the token format matches what the tracing system needs.

## Out of Scope

- Conversation history (Module 3 adds this)
- Image attachments (Module 2 adds this)
- Logging individual retry attempts (not required; can be suggested at Finish)
- Reusing a single client instance (the design creates one per call)
- Filtering which exceptions trigger retry (you chose to retry all exceptions)
