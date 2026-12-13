# Execution Plan: Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**Action:** Add the `get_my_expense_claims` tool after the existing `search_handbook` tool.

**Changes:**
- Add a Pydantic model `GetMyExpenseClaimsInput` with no fields (enforces zero inputs)
- Add helper function `_load_expense_claims()` to read and parse `data/expense_claims.csv` with error handling
- Add `@mcp.tool()` decorated function `get_my_expense_claims(ctx: Context)` that:
  - Reads `asker_id` from `ctx.request_context.meta` using `getattr()`
  - Raises an error if `asker_id` is `None`
  - Loads claims from CSV
  - Filters claims where `employee_id` matches `asker_id`
  - Sorts by `submitted_on` descending (newest first)
  - Returns JSON list of claim dictionaries
- Use `logger.info()` for logging, never `print()`

**Estimated lines:** ~60 lines added

## Tests to Write

No new test files needed. The existing `tests/test_module3a.py` is locked and complete. I may add an optional test file if I want to verify edge cases beyond the locked tests.

## Tests to Run

1. `uv run pytest tests/test_module3a.py` - All 7 tests must pass
2. `uv run tools_check.py --as E017` - Should list only EXP-0033
3. `uv run tools_check.py --as E012` - Should list EXP-0031 and EXP-0027 in that order
4. `uv run check.py` - All quality checks must pass

## What Will NOT Be Done

- No changes to `mcp_runtime.py`, `handler.py`, or the chat page (they already work, and the agent to call this tool comes in module 3b)
- No changes to `tests/test_module3a.py` (it's locked)
- No changes to the data CSV files (they're synthetic test data)
- No authentication or authorization logic (the desk handles that separately; the tool trusts the `asker_id` it receives)
- No pagination (the dataset is small and this is a learning module)
- No caching of CSV data (each call reads fresh; acceptable for a demo with ~6 total claims)

## Order of Work

1. Write the helper function to load CSV
2. Write the empty Pydantic input model
3. Write the tool function with asker validation
4. Run all tests and verify success criteria
