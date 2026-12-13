# Execution Plan: Module 4 - Claim Decision Rules

## Files to Change

### 1. `claim_rules.py` (modify)
Fill in the `decide_claim()` function with the three rules: FIN-001 meal limit, FIN-003 deadline, FIN-008 duplicate. The function is currently a stub with `raise NotImplementedError`.

**What changes:**
- Parse the expense_date string to a date object
- Build a set of (normalized_vendor, expense_date) pairs from earlier_claims for duplicate detection
- Check FIN-001: look up the grade in rules["meal_limit"], compare amount to limit
- Check FIN-003: calculate (today - expense_date).days, compare to rules["max_age_days"]
- Check FIN-008: normalize the vendor, check if (normalized_vendor, expense_date) is in the earlier set
- Determine decision and decided_by based on which checks passed
- Return the decision dict with the three checks

**Order:** This is the only file that changes in this module.

## Tests to Run

### 1. `tests/test_module4.py` (locked, do not modify)
The 11 existing tests verify:
- A claim passing all three rules is approved with AUTO-001
- Exactly at the meal limit passes, one rupee over goes to manager review
- Limits depend on grade (grade 1/2/3 have different limits)
- Unknown grade goes to manager review
- 30 days old passes, 31 days is refused by FIN-003
- Duplicate is refused by FIN-008, same vendor on different day is not a duplicate
- Duplicate wins over deadline when both fail
- Each check has a "checked" field and a boolean "passed" field

### 2. `uv run pytest` (all tests)
Verify that the earlier modules' tests (Module 1-3) still pass after this change. Since `decide_claim()` is new functionality and the given files don't change, this should pass without issues.

### 3. End-to-end test with `ask.py`
Run `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`. This tests the full flow from receipt reading through claim decision. The expected result is "Approved automatically (AUTO-001)".

### 4. `uv run check.py`
Verify code style and formatting standards pass on the modified file.

## What We Will Not Do

- **No changes to given files:** `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py` are given and work correctly. They don't need changes.

- **No changes to locked tests:** `tests/test_module4.py` is locked. If we want additional tests, they go in a new file, but the 11 locked tests already cover the requirements thoroughly.

- **No extra features:** The module asks only for the three rules. Additional validation (e.g., negative amounts, future dates, vendor name length limits) would be useful in a real system but is out of scope here.

- **No optimization beyond the set lookup:** The set-based duplicate detection is already efficient (O(1) lookup). Further optimization like caching or memoization is unnecessary for this module's scope.

## Implementation Strategy

This is a single unit of work: implement `decide_claim()` in one pass, since the three rules are closely related and share the same return structure. The implementation will:

1. Parse the expense_date string to a date object
2. Build the duplicate detection set once at the start
3. Run all three checks, recording each result
4. Determine the final decision based on the check results
5. Return the structured result

The function is pure and deterministic, so it's straightforward to implement and test.
