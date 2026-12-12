# Requirements Verification Questions - Module 1

Please answer each question by writing your choice (A, B, C, D, or Other) on the `[Answer]:` line.

---

## Q1: What exceptions should trigger a retry?

The Gemini API can fail in different ways. Which failures should we retry?

**A.** Retry any exception from the Gemini call (network errors, rate limits, server errors, authentication failures)  
**B.** Retry only specific exceptions like rate limits (429) and server errors (5xx), but not authentication errors  
**C.** Retry all exceptions except those that clearly won't succeed (like invalid API key)  
**D.** Let tenacity's default behavior handle it (retry on all exceptions)  

**Recommended: D** - The tests expect any failure to trigger a retry, and tenacity's default retries all exceptions. The module prompt says "when Gemini is busy," suggesting transient failures, but doesn't require filtering specific error types.

[Answer]:A 

---

## Q2: How should the duration be measured?

The function must return how long the call took, including retries. What should this measure?

**A.** Only the time spent in successful API calls (exclude retry waits)  
**B.** The total wall-clock time from function start to successful return (includes retries and waits)  
**C.** The sum of all individual API call durations (exclude wait times between retries)  
**D.** Other (please describe)

**Recommended: B** - The docstring says "the seconds the call took, including any retries," which means total elapsed time. This tells us the real user-facing latency.

[Answer]: B

---

## Q3: What should happen if the response has no text?

Gemini might return a response with empty text in edge cases. How should we handle this?

**A.** Raise an error (treat it as a failed call)  
**B.** Return an empty string "" for the reply field  
**C.** Retry the call (treat empty response as a failure)  
**D.** Other (please describe)

**Recommended: B** - The docstring says `reply: the answer's text ("" if there is none)`, which explicitly handles this case. The desk can show an empty reply to the user.

[Answer]:B

---

## Q4: Where should we apply the @retry decorator?

The tenacity retry decorator needs to wrap the API call. What's the best structure?

**A.** Put @retry directly on call_gemini() itself  
**B.** Create an inner function with @retry that makes the actual API call, called from call_gemini()  
**C.** Use retry() as a function wrapper inside call_gemini()  
**D.** Other (please describe)

**Recommended: B** - This keeps the @traceable decorator on the outer function (so LangSmith sees one call with correct total duration), while @retry wraps just the API call logic. This separates retry logic from duration tracking and result formatting.

[Answer]: B

---

## Q5: What error message should GeminiAPIError contain?

After 3 failed attempts, we raise GeminiAPIError. What should the message say?

**A.** A technical description including the last exception details  
**B.** A short user-friendly message like "Gemini API unavailable after 3 attempts"  
**C.** Just "API Error" (handler.py provides the user-facing message)  
**D.** Other (please describe)

**Recommended: B** - The rules say "raise GeminiAPIError with a short message," and handler.py converts it to a friendly reply. A short technical message helps with logging while keeping it concise.

[Answer]: B

---

## Q6: Should we log each retry attempt?

The logger is configured in gemini_client.py. Should we log retry attempts?

**A.** Yes, log each attempt with logger.warning() so we can see retry behavior in production  
**B.** No, the module only requires the basic call to work; logging can be added later  
**C.** Yes, but only log the final failure before raising GeminiAPIError  
**D.** Other (please describe)

**Recommended: B** - The module requirements don't mention logging retries, and the classroom workflow says "build only what the prompt asks for." We can suggest this at Finish if useful.

[Answer]:B 

---

## Assumptions

Based on the code I've read, I'm making these assumptions:

1. **API client creation**: We create a new `genai.Client` on each call rather than reusing one client instance (the docstring shows creating it in the function).

2. **Token count format**: The returned dict's `usage_metadata` uses keys `input_tokens`, `output_tokens`, `total_tokens` (matching what handler.py expects), mapped from Gemini's `prompt_token_count`, `candidates_token_count`, `total_token_count`.

3. **Response structure**: The Gemini response object has a `.text` attribute for the reply and `.usage_metadata` with the token counts (based on test file's FakeClient).

4. **Error propagation**: Any exception during client creation (like missing API key) should propagate immediately without retries, since those won't succeed on retry.

5. **Wait time range**: The exponential backoff with `multiplier=1, min=1, max=4` means: first retry waits 1 second, second retry waits 2 seconds (capped at 4 max, though 2^1=2 is under the cap).

Please confirm these assumptions are correct, or let me know what needs adjusting.
