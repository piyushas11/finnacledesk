# Requirement Verification Questions: Module 3a

## Q1: Error handling for missing asker
When a call arrives with no asker_id in the request meta, what should the error message say?

**Options:**
- A. "Missing asker_id in request metadata"
- B. "No asker found" 
- C. "Authentication required"
- D. Other (please describe)

**Recommended:** A — Clear and specific about what's missing, matches the test expectation ("asker" in message).

**Reason:** The test checks for "asker" in the error message (lowercase). Option A includes "asker" and states the technical problem clearly.

[Answer]: A 

---

## Q2: Empty result for unknown employee
When an employee_id exists in employees.csv but has no claims in expense_claims.csv, should the tool return an empty list `[]` or raise an error?

**Options:**
- A. Return an empty list `[]`
- B. Raise an error "No claims found"
- C. Return `{"claims": [], "message": "No claims found"}`
- D. Other (please describe)

**Recommended:** A — An employee with no claims is normal, not an error.

**Reason:** The test `test_an_unknown_employee_gets_no_claims` expects `[]`. This is cleaner than an error for a valid state.

[Answer]: A 

---

## Q3: CSV file error handling
If `data/expense_claims.csv` is missing or unreadable when the tool is called, should the tool:

**Options:**
- A. Raise an error immediately: "Cannot read expense_claims.csv"
- B. Log the error to stderr and return an empty list
- C. Let the Python exception propagate (FileNotFoundError)
- D. Other (please describe)

**Recommended:** A — Fail fast with a clear message.

**Reason:** A missing data file is a system configuration error, not a recoverable state. The caller should know immediately.

[Answer]: A 

---

## Q4: Date sorting
Claims should come "newest first" by which date field?

**Options:**
- A. `expense_date` (when the expense happened)
- B. `submitted_on` (when the claim was submitted)
- C. Either field (they should be close enough)
- D. Other (please describe)

**Recommended:** B — `submitted_on` is the natural timeline for a claims list.

**Reason:** Employees typically care about "my recent claims" meaning recently submitted. The test shows E012's EXP-0031 (submitted 2026-12-02) before EXP-0027 (submitted 2026-11-21), confirming `submitted_on` order.

[Answer]: B 

---

## Q5: Amount field format
The description states amounts are "in rupees". Should the amount be:

**Options:**
- A. An integer (e.g., `4200`)
- B. A float/number (e.g., `4200.0` or `4200.5`)
- C. A string with currency (e.g., `"₹4200"`)
- D. Other (please describe)

**Recommended:** B — Keep it as a number matching the CSV.

**Reason:** The CSV has numeric amounts. JSON numbers preserve the value for calculations. The description "in rupees" tells the AI model the currency unit, not the format.

[Answer]: B 

---

## Assumptions

1. **CSV structure is stable**: The CSV columns match the test expectations exactly (8 fields). No schema changes are coming in this module.

2. **No pagination needed**: The tool returns all claims for one employee. Since this is a demo with ~6 claims total, performance is not a concern.

3. **Decided_by can be empty**: The CSV shows EXP-0033 has an empty `decided_by` field. The tool passes it as-is.

4. **The tool doesn't validate employee existence**: If the asker_id isn't in employees.csv, the tool still runs and returns claims (or an empty list). The desk handles authentication separately.

5. **One CSV file location**: `data/expense_claims.csv` is relative to the project root where the MCP server runs. The server's `cwd` in `mcp_runtime.py` ensures this.

6. **Status values are strings**: `status` can be "pending", "approved", etc. The tool returns them as strings from the CSV.
