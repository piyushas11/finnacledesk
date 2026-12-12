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
