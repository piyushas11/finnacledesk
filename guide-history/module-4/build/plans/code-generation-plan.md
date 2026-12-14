# Code Generation Plan: Module 4 - Claim Decision Rules

## Implementation Steps

### Step 1: Parse the expense date
- [x] Parse `claim["expense_date"]` from string "YYYY-MM-DD" to a `date` object using `date.fromisoformat()`
- [x] This allows date arithmetic for the deadline check

### Step 2: Build the duplicate detection set
- [x] Create an empty set `earlier_set`
- [x] For each claim in `earlier_claims`:
  - [x] Normalize the vendor: `" ".join(vendor.lower().split())` (lowercase, single spaces)
  - [x] Parse the expense_date string to a date object
  - [x] Add `(normalized_vendor, expense_date)` tuple to the set
- [x] This set enables O(1) duplicate lookups

### Step 3: Check FIN-001 (meal limit)
- [x] Get the employee's grade from `claim["grade"]`
- [x] Look up the limit in `rules["meal_limit"].get(grade)`
- [x] If the grade has no limit (None), the check fails (unclear case)
- [x] If the amount is at or below the limit, the check passes; otherwise it fails
- [x] Create the check dict: `{"rule_id": "FIN-001", "name": "Meal limit for grade", "checked": "<amount> against limit <limit> for grade <grade>", "passed": <boolean>}`
- [x] Use rupee symbol ₹ in the "checked" message for consistency with the existing code

### Step 4: Check FIN-003 (deadline)
- [x] Calculate the age in days: `(today - expense_date).days`
- [x] Get the max age from `rules["max_age_days"]`
- [x] If age <= max_age_days, the check passes; otherwise it fails
- [x] Create the check dict: `{"rule_id": "FIN-003", "name": "Within deadline", "checked": "<age> days old, deadline is <max> days", "passed": <boolean>}`

### Step 5: Check FIN-008 (duplicate)
- [x] Normalize the claim's vendor: `" ".join(claim["vendor"].lower().split())`
- [x] Check if `(normalized_vendor, expense_date)` is in `earlier_set`
- [x] If found, the check fails (duplicate); otherwise it passes
- [x] Create the check dict: `{"rule_id": "FIN-008", "name": "Not a duplicate", "checked": "vendor <vendor> on <date> against <N> earlier claims", "passed": <boolean>}`

### Step 6: Determine the decision and decided_by
- [x] Check if FIN-008 failed (duplicate): return "refused" with decided_by "FIN-008"
- [x] Else check if FIN-003 failed (late): return "refused" with decided_by "FIN-003"
- [x] Else check if FIN-001 failed or the grade has no known limit: return "manager_review" with decided_by ""
- [x] Else all three passed: return "approved" with decided_by "AUTO-001"

### Step 7: Return the result
- [x] Return `{"decision": <decision>, "decided_by": <decided_by>, "checks": [check1, check2, check3]}`
- [x] The checks list is in order: FIN-001, FIN-003, FIN-008

## Implementation Notes

**Why this order:** We build the duplicate set first (step 2) because it's needed for step 5. Then we run the three checks in order (steps 3-5). Finally, we determine the decision based on the check results (step 6), following the priority: duplicate > deadline > meal limit.

**Vendor normalization:** `" ".join(vendor.lower().split())` converts "Cafe  Aroma " to "cafe aroma" by splitting on whitespace (which removes extra spaces) and joining with single spaces.

**Date parsing:** `date.fromisoformat()` parses "YYYY-MM-DD" strings. It's the inverse of `date.isoformat()`.

**Edge cases handled:**
- Empty grade string: `rules["meal_limit"].get("")` returns None, so the check fails and goes to manager review
- Grade not in the dict: `.get()` returns None, same result
- Zero earlier claims: empty set, so no duplicates found
- Amount exactly at limit: `<=` comparison means it passes

**Testing strategy:** After implementing, run `uv run pytest tests/test_module4.py` first to verify the core logic, then `uv run pytest` to ensure earlier modules still work, then the end-to-end test with ask.py, and finally check.py for style.
