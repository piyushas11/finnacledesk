# Requirements: Module 4 - Claim Decision Rules

## Goal
Build `decide_claim()` in `claim_rules.py` to approve, refuse, or escalate an expense claim using three business rules, implemented in pure Python with no AI, file access, or database calls. The function must be deterministic and easy to test.

## Functional Requirements

### FR1: Meal limit check (FIN-001)
The claim amount must be at or below the meal limit for the employee's grade. The limits are: grade 1 = ₹1,500, grade 2 = ₹2,000, grade 3 = ₹2,500. If the grade is unknown or empty, or the amount exceeds the limit, the check fails.

**How tested:** Unit tests verify ₹2,500 for grade 3 passes, ₹2,501 goes to manager review, and grade "" goes to manager review.

### FR2: Deadline check (FIN-003)
The expense date must be at most 30 calendar days old. The age is calculated as (today - expense_date).days. If the difference is 30 or less, the check passes; if 31 or more, the claim is refused with decided_by "FIN-003".

**How tested:** Unit tests verify expense_date 30 days old passes, 31 days is refused by FIN-003.

### FR3: Duplicate check (FIN-008)
A claim is a duplicate if an earlier claim from the same employee has the same vendor and expense date. Vendors are compared ignoring capitals and extra spaces: "Cafe  Aroma " matches "CAFE AROMA". The comparison uses a set of (normalized_vendor, date) pairs built once from earlier_claims, so each check is one fast lookup.

**How tested:** Unit tests verify "Cafe  Aroma " on 2026-12-07 is refused (FIN-008) if earlier_claims has "CAFE AROMA" on 2026-12-07, but the same vendor on a different date is not a duplicate.

### FR4: Decision logic
The function evaluates all three rules and returns the decision:
- **Refused:** If FIN-008 fails (duplicate), return decided_by "FIN-008". Otherwise, if FIN-003 fails (deadline), return decided_by "FIN-003". A duplicate wins over a late claim.
- **Approved:** Only if all three rules pass, return decided_by "AUTO-001".
- **Manager review:** If the amount is over the meal limit, or the grade has no limit, or any check is unclear, return decided_by "" (empty string). Anything not clearly fine goes to a person, never to automatic approval.

**How tested:** Unit tests verify approved claims pass all three, over-limit goes to manager review, duplicates and late claims are refused with the correct rule_id, and duplicates take precedence.

### FR5: Check details
Return a list of three check objects, one per rule, in order: FIN-001, FIN-003, FIN-008. Each check records:
- `rule_id`: the rule identifier
- `name`: a short description of the rule
- `checked`: what was compared (e.g., "₹2,600 against limit ₹2,500 for grade 3")
- `passed`: True or False

**How tested:** Unit tests verify each check has a truthy "checked" field and a boolean "passed" field.

## Guardrails

### G1: Pure function (no side effects)
`decide_claim()` must not call an AI, read files, access a database, or check the system clock. Everything it needs arrives as arguments. This makes the function deterministic: the same inputs always give the same output, which is essential for testing and for safety (a decision function that can be influenced by external data or by prompt injection is not safe to trust with money).

**How enforced:** The function signature takes only four arguments (claim, rules, earlier_claims, today), and the implementation uses only those arguments and standard library date operations. Code review confirms no imports of AI libraries, file I/O, or database clients.

### G2: Fail-safe decisions
Anything uncertain or risky goes to a human reviewer, never to automatic approval. For example, if the employee's grade is unknown, we cannot verify the meal limit, so the claim goes to manager review. If the claim is over the limit, it goes to review. Only a claim that clearly passes all three rules is approved automatically.

**How enforced:** The decision logic explicitly checks for edge cases (grade not in rules, amount over limit) and returns "manager_review" with decided_by "". The tests verify these cases go to review, not approval.

### G3: Duplicate detection accuracy
Duplicates must be caught reliably. Vendors are normalized (lowercase, single spaces) to avoid missing duplicates because of different capitalization or spacing. The comparison uses a set for O(1) lookup speed, so it scales well even if an employee has many earlier claims.

**How enforced:** The implementation builds a set of (normalized_vendor, expense_date) pairs once at the start, using `" ".join(vendor.lower().split())` to normalize. Each duplicate check is then `(normalized_vendor, expense_date) in earlier_set`.

## Success Criteria

1. `uv run pytest tests/test_module4.py` passes all 11 locked tests.
2. `uv run pytest` passes all tests including earlier modules.
3. `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` returns "Approved automatically (AUTO-001)".
4. `uv run check.py` passes every line.
