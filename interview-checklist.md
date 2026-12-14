# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

MODULE 1:
Q1. Walk me through your architecture. Why this many parts?
FinnacleDesk is a Finance Help Desk application built on a modular architecture that separates the user interface, request routing, and AI communication. Each component handles one specific task so the app doesn't rely on one large block of code:
• Chat page (ui/): The frontend where employees enter their questions.
• Server & Handler (main.py & handler.py): main.py receives incoming requests, and handle(message, asker) in handler.py manages the request flow and response.
• Model (gemini_client.py): Contains call_gemini(), which communicates with Google's Gemini API.
• LangSmith: Tracks AI calls, token usage, latency, and cost.
Separating these components makes it easier to test, debug, and fix errors—like updating the Gemini client without rewriting the UI—and makes it easy to add agents and tools in later modules.

Q4. What happens when the model's API fails or limits you?
I implemented retry handling using Tenacity with exponential backoff for a maximum of three attempts. If the first attempt fails, the app waits 1 second before retrying, and 2 seconds after the next failure, giving the API time to recover instead of flooding it with requests. If all attempts fail, it raises a GeminiAPIError, which handler.py turns into a friendly error message instead of crashing. I verified this with a live API call where Gemini returned HTTP 503 on the first try and HTTP 200 on the second.

Q5. What data goes to model? and shoud it?
The application sends only the user's message and a system instruction to Gemini, using made-up dummy data rather than real employee financial records. To keep things secure, the API key is stored in a .env file and accessed via environment variables so it is never hardcoded or exposed. Additionally, the employee ID (asker) is taken from the authenticated request and passed separately to the handler rather than being extracted from the message, keeping identity data separate from the AI payload.

Q7. What does one answer cost, and how slow is it?
I track cost and speed using Gemini's usage_metadata and total request duration. For one test query, the usage was 82 total tokens (44 input and 38 output). The app also records the total response time in seconds, including retry attempts and wait times, while LangSmith tracks the exact monetary cost per run. Monitoring both metrics helps me see how expensive and slow each answer is and spot ways to optimize it.

Q8. What did you build, and how does it work?
I built FinnacleDesk, a Finance Help Desk application that answers employee queries. In Module 1, my main task was implementing call_gemini() in gemini_client.py to connect the app to Gemini. I used Kiro to understand the requirements, plan the execution, and generate the code for API calls, exponential backoff retries, token tracking, and response-time measurement. Afterward, I verified everything using both Kiro and manual test cases.

Module 2:

Q2. How do you know the AI's answer is right?
Instead of relying on the model's memory, our RAG pipeline first retrieves the most relevant passages from the official handbook using vector similarity search (search()) and passes them as context. Then, a deterministic Python check (found_rule_ids()) verifies any rule IDs mentioned in the AI's reply against the actual retrieved passages, stripping out hallucinated sources like FIN-099 so every displayed citation can be traced directly back to the handbook.

Q6. Which data structure or algorithm does your system rely on, and why?
The system relies on dense vector embeddings stored in a Chroma vector index, paired with cosine similarity search to match user questions to handbook rules. Each rule and incoming question is converted into a list of numbers representing its semantic meaning, allowing Chroma to quickly measure the angle between vectors and rank the closest matches (1 - cosine distance), even when the user's phrasing doesn't share exact keywords with the policy text.

Q7. What does one answer cost, and how slow is it?
Each answer costs only a fraction of a cent, driven by two Gemini API calls: embedding the short user question (embed_question()) and generating the reply from the retrieved TOP_K rules, which we track directly using the input and output token counts logged on every response. End-to-end latency is typically 1 to 3 seconds—the local Chroma vector lookup and Python citation check (found_rule_ids()) take only milliseconds, so almost all of the wait time comes from the two Gemini network round-trips and output token generation.

Q8. What did you build, and how did you work?
I built FinnacleDesk, a Retrieval-Augmented Generation (RAG) Finance help desk that chunks a company policy handbook into individual rules (split_into_rules()), retrieves the closest matches via Chroma vector search (search()), and deterministically filters AI citations (found_rule_ids()) so every answer is grounded in real policy rules without hallucinated sources. I built it iteratively using AI pair programming (Kiro) guided by a structured G.U.I.D.E. workflow—defining requirements and execution plans before writing code, enforcing scope boundaries, and verifying every change against an automated pytest suite and end-to-end CLI/UI checks.


MODULE 3A:

Q1. Walk me through your architecture. Why this many parts?
We split the architecture into four small parts so that user security, AI boundaries, and file reading never mix.
Here is how a request moves through those pieces:
1. System Identity (_meta): The app runtime attaches asker_id to hidden request metadata behind the scenes, so the AI can never fake who is asking.
2. Empty Input Model (GetMyExpenseClaimsInput): A Pydantic model with zero fields ensures the tool takes no arguments, leaving the AI nowhere to pass someone else's ID.
3. CSV Loader (_load_expense_claims()): A dedicated helper reads data/expense_claims.csv and fails fast if the file is missing or unreadable.
4. Tool Function (get_my_expense_claims): It checks that asker_id is present, filters and sorts that user's claims newest-first, returns JSON, and logs only to stderr so stdout stays clean.


Q3. What is the agent not allowed to do, and how is that enforced?
The biggest rule here is that the agent can never look up someone else's expense claims, pass an employee ID, or run the tool anonymously. Instead of relying on prompts to ask the AI to "behave," we built hard guardrails straight into the code:
• No ID inputs: An empty input model (GetMyExpenseClaimsInput) leaves the AI nowhere to pass an employee ID.
• System-only identity: It grabs asker_id strictly from hidden runtime metadata (_meta), ignoring the AI.
• No anonymous runs: Missing asker_id immediately throws an error instead of returning default data.
• Clean output: Logs go strictly to stderr so nothing breaks the stdout connection.

Q5. What data goes to the model, and should it?
Only the asking employee's own expense claims—and nothing else—go to the model, and yes, that is exactly how it should work.
Our backend filters the CSV first, so the AI only ever sees that specific person's records (or an empty list [] if they have none). We never pass the full file and ask the AI to filter it, because an AI can be tricked into leaking data sitting in its memory. Once our code guarantees the rows belong strictly to the user, the model needs those fields to calculate totals and answer questions in plain English.

Q7. What does one answer cost, and how slow is it?
One answer costs only a fraction of a paisa (under ₹0.10) and takes about 1 to 2 seconds to come back.
Here is what is actually happening behind the scenes for each request:
• The Cost: Because the tool filters the CSV on your laptop first and only sends a few rows of JSON to the AI model, the token count stays tiny—costing virtually nothing per question.
• The Speed: Reading a small CSV file locally takes less than a millisecond, and spinning up the local MCP connection takes a brief moment. Almost all of that 1–2 second wait is just the AI model reading the claims and writing a plain-English reply.

Q8. What did you build, and how did you work?
I built get_my_expense_claims, a secure MCP tool that returns only the asking employee's own expense claims (newest first) by pulling their ID from hidden system metadata (_meta) instead of tool inputs.
To get there, we clarified edge cases and planned our changes upfront so we only modified server.py, separated CSV loading from tool logic, kept logs strictly off stdout, and verified everything with automated tests.

MODULE 3B:

Q1. Walk me through your architecture. Why this many parts?
The system is split into a pre-check guard (guard.py) and a two-node LangGraph loop (agent.py), with handler.py coordinating them. Keeping the guard separate means unauthorized requests are blocked in pure Python before we ever spend tokens on an AI call. Inside the agent, separating the model step from the tool step keeps the loop clean, predictable, and easy to trace—no extra layers than what's needed to ask, fetch data, and answer.

Q3. What is the agent not allowed to do, and how is that enforced?
First, it isn't allowed to look up or reveal another employee's expense claims. That’s enforced deterministically in handler.py using guard.refusal_for(), which uses a regex word-boundary check (\b[Ee]\d{3,4}\b) to block any foreign staff ID before the AI model is ever called. Second, it isn't allowed to loop endlessly—a conditional edge right after the model node checks ai_calls < 4 (MAX_AI_CALLS), forcing the graph to stop at 4 calls and fall back to a Finance team message.

Q6. Which data structure or algorithm does your system rely on, and why?
It relies on a directed cyclic state graph (a LangGraph StateGraph) backed by a shared state dictionary. Using a state machine instead of a loose while loop lets us pass conversation history, step logs, tool results, and token counters cleanly between nodes, while a single conditional edge controls whether the cycle continues or exits.

Q7. What does one answer cost, and how slow is it?
A refused question costs zero tokens and returns almost instantly since it never hits the model. A normal question usually takes 2 AI calls—one to decide which tool to run and one to write the final answer—plus the MCP tool execution time in between, totaling around a few hundred to a couple thousand tokens and roughly 1 to 3 seconds depending on model latency. Even in the worst case, the 4-call cap keeps both cost and latency strictly bounded.

Q8. What did you build, and how did you work?
I built the privacy guard in guard.py and the LangGraph model-tool agent loop in agent.py for FinnacleDesk. I worked iteratively: first locking down the requirements and execution plan, then building and unit-testing the regex guard on its own before wiring up the LangGraph loop, and finally verifying everything end-to-end with pytest, ask.py, and check.py.

MODULE 4:

Q3. What is the agent not allowed to do, and how is that enforced?
First, the decision engine is not allowed to call an AI, read files, hit a database, or check the system clock, decide_claim() is enforced as a pure, deterministic Python function that only uses the arguments passed into it (claim, rules, earlier_claims, today). Second, it is never allowed to auto approve anything uncertain or risky: if a claim is even ₹1 over the meal limit or the employee's grade has no known limit, the code explicitly routes it to manager_review instead of AUTO-001.

Q6. Which data structure or algorithm does your system rely on, and why?
It relies on a hash set of normalized (vendor, expense_date) tuples built once from earlier_claims. Instead of scanning every earlier claim one by one, which gets slower as an employee's history grows, a set checks whether we have seen that exact vendor and date before in a single O(1) lookup.

Q7. What does one answer cost, and how slow is it?
The decision step itself costs zero AI tokens and runs in microseconds because it is pure in memory Python date subtraction, a dictionary lookup for the grade limit, and an O(1) set lookup for duplicates, with no network or database calls.

Q8. What did you build, and how did you work?
I built decide_claim() in claim_rules.py to evaluate expense claims against three rules—meal limit (FIN-001), 30-day deadline (FIN-003), and duplicates (FIN-008), and return a clear decision (AUTO-001, FIN-003, FIN-008, or manager_review) with human readable check details. I worked by locking down the edge cases in the requirements first, keeping all changes strictly inside claim_rules.py, and verifying with the 11 locked unit tests in test_module4.py, ask.py, and check.py.

MODULE 5:

Q3. What is the agent not allowed to do, and how is that enforced?
The agent is not allowed to approve or reject expense claims on its own, alter locked database states, or commit transactions directly. It also cannot read, log, or expose the secret signing key stored in data/approval.key. These boundaries are enforced through cryptographic HMAC-SHA256 token verification, strict token format and expiry checks, and a single guarded SQL UPDATE (WHERE status = 'manager_review') that prevents unauthorized or duplicate state changes.

Q6. Which data structure or algorithm does your system rely on, and why?
The system relies on HMAC-SHA256 (a keyed cryptographic hash algorithm) paired with constant-time string comparison (hmac.compare_digest). HMAC ensures that approval links cannot be forged or tampered with because only the server holds the secret key to generate a valid 64-character hex signature. Using compare_digest instead of standard == prevents timing attacks by ensuring signature checks take the exact same amount of time regardless of where a mismatch occurs.

Q8. What did you build, and how did you work?
I built a secure, tamperproof manager approval workflow for expense claims, implementing token signing, validation (check_token), and atomic database updates (record_decision). To build this safely, I first verified all edge cases, such as token expiry boundaries, whitespace handling, and database transaction isolation, before writing code. I then implemented the logic iteratively against locked test suites, ensuring the secret key stayed protected and all security checks happened in the right order.

MODULE 6:

Q1. Walk me through your architecture. Why this many parts?
The system is split into four clean parts: scenarios.yaml (test inputs and expected outcomes), recordings/ (saved Gemini responses), the test runner (test_evals.py and conftest.py), and a GitHub Actions workflow (evals.yml). Separating test data from the runner lets us add new edge cases in plain YAML without touching any Python code. Meanwhile, separating recorded model responses from live calls lets CI/CD run deterministic checks on every push without needing API keys or burning credits.

Q2. How do you know the AI's answer is right?
We validate every response against explicit expectations defined in scenarios.yaml, checking both the final decision (such as approved or manager_review) and the specific policy rule applied (like AUTO-001). The evaluation runner also tracks a hallucination rate by verifying that the model's claims stay grounded in actual receipt data and database records rather than making up details. By running these checks in replay mode against locked test suites, we prove the system catches prompt injections and applies rules consistently after every code change.

Q7. What does one answer cost, and how slow is it?
In replay mode, which we use for automated testing and GitHub CI, each answer costs $0.00 and runs almost instantaneously (in milliseconds) because it reads prerecorded responses from disk instead of calling the live API. When run in live or record mode against Gemini, a single receipt evaluation incurs a tiny fraction of a cent in token fees and takes roughly one to two seconds due to network latency and multimodal image processing. The eval report logs these exact cost and latency metrics after every run so we can spot performance regressions early.

Q8. What did you build, and how did you work?
I expanded the automated evaluation suite in evals/scenarios.yaml by adding two critical end-to-end test cases: a standard meal receipt (receipt-normal) that auto approves under AUTO-001, and a prompt injection receipt (receipt hidden instruction) that safely routes to manager_review. Following the G.U.I.D.E. workflow, I first verified exact parameter requirements, like employee IDs and confirmation strings, so the cases would match existing recordings without creating new ones. Finally, I validated the changes using pytest in replay mode to confirm all 14 evaluation cases passed cleanly without altering claims.db.