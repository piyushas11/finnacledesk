# Code Generation Plan: Module 3a

## Steps

### 1. Add CSV loading helper function
- [x] Write `_load_expense_claims()` helper function that:
  - Opens `data/expense_claims.csv` with UTF-8 encoding
  - Uses Python's `csv.DictReader` to parse rows into dictionaries
  - Returns a list of claim dictionaries
  - Raises `RuntimeError("Cannot read expense_claims.csv")` if file is missing or unreadable
  - Converts `amount` field from string to float for each claim
  - Logs to stderr with `logger.info()` when loading

### 2. Add empty Pydantic input model
- [x] Define `GetMyExpenseClaimsInput` class inheriting from `BaseModel`
  - No fields defined (empty class body or `pass`)
  - This enforces that the tool accepts zero arguments
  - Prevents the AI model from specifying an employee ID

### 3. Add the tool function
- [x] Define `get_my_expense_claims(ctx: Context) -> str` with `@mcp.tool()` decorator
  - Write comprehensive docstring describing:
    - What the tool does (returns the calling employee's expense claims)
    - That it takes no input
    - Return format: JSON list of claims, newest first
    - All 8 fields with their formats (dates as YYYY-MM-DD, amounts in rupees as numbers)
  - Read `asker_id` using `getattr(ctx.request_context.meta, "asker_id", None)`
  - If `asker_id` is `None`, raise `ValueError("Missing asker_id in request metadata")`
  - Log the call with `logger.info("get_my_expense_claims called by %s", asker_id)`
  - Call `_load_expense_claims()` to get all claims
  - Filter claims: keep only where `claim["employee_id"] == asker_id`
  - Sort filtered claims by `submitted_on` date, descending (newest first)
  - Return `json.dumps(sorted_claims, ensure_ascii=False)`

### 4. Import csv module
- [x] Add `import csv` at the top of the file with other imports

### 5. Run tests and verify
- [x] Run `uv run pytest tests/test_module3a.py` - all 7 tests must pass
- [x] Run `uv run tools_check.py --as E017` - verify only EXP-0033 appears
- [x] Run `uv run tools_check.py --as E012` - verify EXP-0031 and EXP-0027 in that order
- [x] Run `uv run check.py` - all checks must pass
- [x] Write test report with actual output from each command

## Key Technical Decisions

**Why use a helper function:** Separates CSV loading logic from the tool logic. Makes the tool function focused and testable. Provides one place for file error handling.

**Why getattr() not dict access:** The `ctx.request_context.meta` is a Pydantic model object, not a dictionary, so we use `getattr()` with a default value instead of `meta["asker_id"]`.

**Why sort by submitted_on:** This is the natural timeline for "my recent claims" from an employee's perspective. The test data confirms this is the expected sort field.

**Why convert amount to float:** Keeps numeric data as numbers in JSON for easier calculations. The CSV stores them as strings but they represent rupee amounts.

**Why ValueError for missing asker:** Standard Python exception for invalid input. The error message includes "asker" to satisfy the test.
