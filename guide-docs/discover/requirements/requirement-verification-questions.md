# Requirements Verification Questions: Module 3b

## Question 1: Staff ID format and case sensitivity
The guard must refuse messages naming another employee's staff ID. Staff IDs are like E012 or e012.

**Should the guard check for:**
A) Only uppercase format (E012)
B) Only lowercase format (e012)
C) Both uppercase and lowercase (E012 and e012) ⭐ **Recommended**
D) Other (please describe)

**Reason:** The task says "for example E012 or e012", and the test file has cases for both uppercase and lowercase. The guard should catch both to be thorough.

[Answer]: C

---

## Question 2: Partial staff ID matches
When checking if a message mentions a staff ID, should the guard:

A) Match only complete staff IDs as separate words (E012 bounded by word breaks)  ⭐ **Recommended**
B) Match staff IDs anywhere in the text, even as part of other words (like in "FILE012")
C) Other (please describe)

**Reason:** Matching complete words only (option A) avoids false positives. A word boundary check ensures E012 is detected but FILE012 isn't mistakenly flagged as containing employee ID E012.

[Answer]: A

---

## Question 3: Multiple staff IDs in one message
If a message mentions both the asker's own ID and another employee's ID (for example "Compare my claims as E017 to E012's"), should the guard:

A) Refuse the message (any other employee ID triggers refusal) ⭐ **Recommended**
B) Allow it (the asker mentioned themselves too)
C) Other (please describe)

**Reason:** The guardrail says "a question about another employee's claims is refused", so any mention of another employee's ID should trigger refusal, even if the asker also mentions themselves.

[Answer]: A 

---

## Question 4: Refusal message wording
For the refusal when another employee's ID is detected, what should the title and reason say?

A) Technical: "Unauthorized access" / "Cannot access other employees' data"
B) Plain and helpful: "Can't access other employees' information" / "I can only show your own expense claims and policies" ⭐ **Recommended**
C) Brief: "Not allowed" / "Access denied"
D) Other (please describe)

**Reason:** The student is learning, so plain English is best. Option B explains what the desk can do, not just what it can't, which is more helpful to the employee.

[Answer]: B

---

## Question 5: LangGraph state structure
The agent returns a dict with reply, steps, ai_calls, tokens, and tool_results. For the LangGraph state:

A) Use a TypedDict with all these fields as the state
B) Use a simple dict and document what keys the state has ⭐ **Recommended**
C) Use a Pydantic model for type safety
D) Other (please describe)

**Reason:** A simple dict (option B) is the most straightforward for this module's scope. The workflow says to keep it simple and focus on the agent loop itself.

[Answer]: B

---

## Question 6: When the agent hits the 4-call limit
If the agent reaches MAX_AI_CALLS (4) without getting a text reply from the model:

A) Return an empty reply ("") and all the steps collected so far ⭐ **Recommended**
B) Return a fallback message like "I need more steps to answer that"
C) Raise an error
D) Other (please describe)

**Reason:** The test expects `result["reply"]` to be `""` when stopped at the limit without a final answer. The handler will then replace it with FINANCE_TEAM_REPLY. This keeps the agent simple and lets the handler decide the fallback.

[Answer]: A

---

## Assumptions

1. **The asker_id format:** I assume the asker_id passed to both functions is always a valid staff ID in uppercase format (like E017), since handler.py checks it against employees.csv first.

2. **Tool errors:** If a tool call fails, the agent should continue and pass the error to the model, letting the model decide how to respond. The test uses a fake model, so error handling can be basic for this module.

3. **Conversation history:** This module doesn't implement conversation memory (the rules say it's in the full build only). The agent starts fresh with just the employee's current message.

4. **Edge routing logic:** After a model step, go to tools if the model asked for tools AND we haven't hit MAX_AI_CALLS yet. After a tool step, always go back to the model. After a model step with no tool requests, end.

5. **Step recording:** Every AI call gets an ai_step(), every tool call gets a tool_step(), appended to the state's steps list in the order they happen.

