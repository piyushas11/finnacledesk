# Code Generation Plan - Module 1: The Gemini Call

## Implementation Steps

### File: `gemini_client.py`

#### Step 1: Add duration tracking
- [x] At the start of `call_gemini()`, record the start time with `start = time.time()`
- [x] This will be used at the end to calculate total elapsed time including retries

**Why:** Requirements FR6 says measure total wall-clock time. We capture the start before any API calls so we include all retry waits.

---

#### Step 2: Create the retry-wrapped inner function
- [x] Define an inner function `_make_api_call()` that takes no parameters
- [x] Decorate it with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`
- [x] This inner function will contain all the API call logic

**Why:** Requirements FR4 specifies retry with these exact parameters. Putting @retry on an inner function keeps @traceable on the outer function so LangSmith sees one call with correct total duration.

---

#### Step 3: Create Gemini client inside the inner function
- [x] Inside `_make_api_call()`, create the client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`

**Why:** Requirements FR1 specifies this exact client creation. We get the key from the environment variable, and creating it inside the retry function means client creation errors won't be retried (which is correct since auth errors won't succeed on retry).

---

#### Step 4: Call the Gemini API
- [x] Call `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
- [x] Return the response object from the inner function

**Why:** Requirements FR1 specifies this exact API call signature with the model name, message text, and system instruction config.

---

#### Step 5: Call the inner function with error handling
- [x] Wrap the call to `_make_api_call()` in a try/except block
- [x] Call `response = _make_api_call()`
- [x] Catch `tenacity.RetryError` (the exception tenacity raises after exhausting retries)
- [x] In the except block, raise `GeminiAPIError("Gemini API unavailable after 3 attempts")`

**Why:** Requirements FR5 says after 3 failures, raise GeminiAPIError with a short message. Tenacity raises RetryError when it gives up, so we catch that and convert it to our custom exception.

---

#### Step 6: Extract reply text from response
- [x] After getting the response, extract the text: `reply_text = response.text if hasattr(response, 'text') and response.text else ""`
- [x] Use defensive code to handle missing or empty text

**Why:** Requirements FR2 says return the reply text, or "" if there is none. Using hasattr and checking for truthiness handles edge cases gracefully.

---

#### Step 7: Extract token counts from response
- [x] Read the token counts from `response.usage_metadata`
- [x] Create the usage dict: `usage_metadata = {"input_tokens": response.usage_metadata.prompt_token_count, "output_tokens": response.usage_metadata.candidates_token_count, "total_tokens": response.usage_metadata.total_token_count}`

**Why:** Requirements FR3 says read real counts from the API response and map them to the format handler.py expects. These field names match what handler.py looks for and what LangSmith needs.

---

#### Step 8: Calculate duration and return result
- [x] Calculate elapsed time: `duration = time.time() - start`
- [x] Return the complete dict: `return {"reply": reply_text, "usage_metadata": usage_metadata, "duration": duration}`

**Why:** Requirements FR6 says return the duration. The dict format matches what the docstring specifies and what handler.py expects.

---

## Code Structure Overview

```
def call_gemini(message_text, system_instruction):
    start = time.time()  # Step 1
    
    @retry(...)  # Step 2
    def _make_api_call():
        client = genai.Client(...)  # Step 3
        response = client.models.generate_content(...)  # Step 4
        return response
    
    try:
        response = _make_api_call()  # Step 5
    except tenacity.RetryError:
        raise GeminiAPIError("...")
    
    reply_text = ...  # Step 6
    usage_metadata = {...}  # Step 7
    duration = time.time() - start  # Step 8
    
    return {...}  # Step 8
```

## Verification After Each Step

After completing all steps:
1. Run `uv run pytest tests/test_module1.py` - all tests should pass
2. Run `uv run ask.py "What is FinnacleDesk?" --as E012` - should return a reply with token counts
3. Run `uv run check.py` - all checks should pass

The tests will verify:
- Correct API call structure (test_it_sends_the_question_and_the_instruction)
- Reply text returned (test_it_returns_the_answer)
- Real token counts (test_it_returns_the_real_token_counts)
- Duration reported (test_it_reports_how_long_the_call_took)
- Retry on failure (test_a_failure_is_retried)
- Give up after 3 attempts (test_it_gives_up_after_three_attempts)
