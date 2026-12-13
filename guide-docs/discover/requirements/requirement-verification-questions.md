# Requirement Verification Questions: Module 4

## Question 1: Vendor normalization for duplicate detection
When comparing vendors to find duplicates, should we normalize only capitals and spaces, or also handle punctuation?

**Options:**
- **A. Normalize only capitals and spaces** (recommended) - The docstring says "ignoring capitals and extra spaces", and the test shows "Cafe  Aroma " matching "CAFE AROMA". This is simpler and matches the specification exactly.
- B. Also remove punctuation - Handle cases like "Café Aroma" vs "Cafe Aroma"
- C. Also normalize common abbreviations - Handle "Cafe" vs "Café" vs "Coffee Shop"
- D. Other (please describe)

**Recommendation:** A
**Why:** The docstring and tests define the requirement precisely: capitals and spaces only. Adding more normalization would go beyond the module's scope.

[Answer]: A 

---

## Question 2: Check message format for "checked" field
What level of detail should the "checked" field contain for each rule?

**Options:**
- **A. Show the values compared and the threshold** (recommended) - For example: "₹2,600 against limit ₹2,500 for grade 3"
- B. Show only the values - For example: "₹2,600, grade 3"
- C. Show a simple statement - For example: "Amount exceeds meal limit"
- D. Other (please describe)

**Recommendation:** A
**Why:** The test requires `check["checked"]` to be truthy and the existing code in `claim_decision.py` shows detailed comparisons like "₹2,000 against the limit of ₹2,000", which helps the employee understand exactly what was checked.

[Answer]: A

---

## Question 3: Date comparison for the deadline
When calculating if a claim is within 30 days, should we count the expense date itself?

**Options:**
- **A. 30 days means the difference is at most 30** (recommended) - If today is Dec 9 and expense_date is Nov 9, that's exactly 30 days old and passes. Nov 8 is 31 days and fails. This matches the test: `test_thirty_days_old_passes` uses expense_date "2026-11-09" with TODAY being date(2026, 12, 9).
- B. 30 days means less than 30 - Only 29 days or less would pass
- C. 30 days means within the same 30-day window - Different calculation method
- D. Other (please describe)

**Recommendation:** A
**Why:** The locked test proves this: (TODAY - expense_date).days == 30 must pass, and .days == 31 must fail.

[Answer]: A

---

## Question 4: Empty or unknown grade handling
If the grade is an empty string or not in the meal_limit dictionary, what should decide_claim return?

**Options:**
- **A. manager_review with decided_by ""** (recommended) - The docstring says "anything not clearly fine goes to a person, never to approval", and the test `test_no_known_limit_for_the_grade_goes_to_the_manager` confirms grade="" goes to manager_review.
- B. refused with a specific rule_id
- C. approved if other rules pass
- D. Other (please describe)

**Recommendation:** A
**Why:** The requirement is explicit: when we can't verify the meal limit (no limit known for the grade), it goes to a manager, not to automatic approval or refusal.

[Answer]: A

---

## Question 5: Order of refusal when multiple rules fail
If a claim fails both the duplicate check (FIN-008) and the deadline check (FIN-003), which rule should be in decided_by?

**Options:**
- **A. FIN-008 (duplicate wins)** (recommended) - The test `test_a_duplicate_wins_over_the_deadline` explicitly checks that a claim that is both duplicate and late returns decided_by "FIN-008".
- B. FIN-003 (deadline wins)
- C. The first rule that fails in order
- D. Other (please describe)

**Recommendation:** A
**Why:** The test proves this explicitly, and it makes sense: a duplicate is a stronger reason for refusal than being late.

[Answer]: A

---

## Assumptions

1. **Date objects:** The expense_date in the claim dict is a string "YYYY-MM-DD" that needs to be parsed into a date object for comparison. The earlier_claims also have expense_date as strings.

2. **Vendor normalization is done once:** We build the set of (normalized_vendor, date) pairs from earlier_claims at the start, then each duplicate check is a single lookup.

3. **All three checks always run:** Even if the first check fails, we still run all three checks and include them in the returned checks list, so the employee can see everything that was evaluated.

4. **Amount is already a number:** The claim dict has amount as a float, not a string.

5. **The checks list order:** Checks are listed in the order FIN-001, FIN-003, FIN-008 as shown in the test.
