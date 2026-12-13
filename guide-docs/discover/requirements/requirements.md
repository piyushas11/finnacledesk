# Requirements: Module 3a - Expense Claims Tool

## Goal
Add a secure MCP tool `get_my_expense_claims` that returns an employee's own expense claims. The tool enforces data privacy: employees see only their own claims, never another employee's data, regardless of how the AI model phrases the request.

## Functional Requirements

### FR1: Tool returns only the asker's claims
The tool reads `data/expense_claims.csv` and returns all rows where `employee_id` matches the asker's ID. If the asker has no claims, return an empty list `[]`.

**Test:** `test_an_employee_sees_only_their_own_claims` verifies E017 sees only EXP-0033. `test_an_unknown_employee_gets_no_claims` verifies `[]` for E999.

### FR2: Claims are sorted newest first
Claims are sorted by `submitted_on` date in descending order (most recent submission first).

**Test:** `test_claims_come_newest_first` verifies E012's claims are ordered EXP-0031 (2026-12-02) then EXP-0027 (2026-11-21).

### FR3: Each claim includes all required fields
Each claim in the result has 8 fields: `claim_id`, `employee_id`, `expense_date` (YYYY-MM-DD), `vendor`, `category`, `amount` (numeric, in rupees), `status`, and `submitted_on` (YYYY-MM-DD).

**Test:** `test_each_claim_has_the_described_fields` checks all 8 fields exist and dates are formatted YYYY-MM-DD.

### FR4: Tool has no input parameters
The tool accepts zero arguments. The model cannot specify an employee ID, so it has no way to request another employee's data.

**Test:** `test_the_tool_takes_no_inputs` verifies the tool's input schema has no properties. A Pydantic model with no fields enforces this in code.

### FR5: Tool exists and is discoverable
The MCP server lists `get_my_expense_claims` as an available tool.

**Test:** `test_the_tool_exists` checks the tool appears in `session.list_tools()`.

## Guardrails

### G1: Asker identity comes from the system, never the model
The tool reads `asker_id` from `ctx.request_context.meta.asker_id`, set by `mcp_runtime.py` when the desk calls the tool. The AI model never sees or sets this value. The tool has no input parameter for employee ID.

**Enforcement:** Use `getattr(ctx.request_context.meta, "asker_id", None)`. If `None`, raise an error immediately. A Pydantic model with no fields prevents the model from passing an employee ID.

**Test:** `test_a_call_with_no_asker_is_refused` verifies the tool raises an error when `asker_id` is missing, and the error message contains "asker".

### G2: Missing data file fails immediately
If `data/expense_claims.csv` is missing or unreadable, the tool raises an error "Cannot read expense_claims.csv" before attempting to filter claims.

**Enforcement:** Check file readability at the start of the tool function. Raise a clear error if the file cannot be opened.

**Test:** Manual test (not in locked tests): rename the CSV and verify the tool fails with the expected message.

### G3: No output to stdout
The MCP server communicates with the desk over stdout using JSON-RPC. Any output to stdout breaks the connection. All logging goes to stderr using Python's `logging` module.

**Enforcement:** Use `logger.info()` or `logger.error()`, never `print()`.

**Test:** Visual inspection during test runs: no spurious output appears. The MCP connection succeeds for all tests.

## How Requirements Will Be Tested

- **Unit tests:** `uv run pytest tests/test_module3a.py` covers FR1–FR5 and G1.
- **Integration test:** `uv run tools_check.py --as E017` and `--as E012` verify the tool works through the full MCP stack and returns only the correct employee's claims (FR1, FR2).
- **Code review:** Visual inspection confirms G2 (file error handling) and G3 (no stdout).
- **Lint check:** `uv run check.py` ensures code quality.
