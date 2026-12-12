# Requirements Verification Questions - Module 2

## Questions

### Q1: Handling malformed handbook sections
If a rule heading in the handbook doesn't match the exact pattern `### **FIN-001 Title**` (for example, it's missing asterisks or has extra spaces), should we:
- **A) Skip it entirely and not include it as a rule** (recommended - keeps only valid, well-formed rules)
- B) Try to parse it with relaxed pattern matching
- C) Raise an error and stop processing
- D) Other (please describe)

**Recommended:** A - The pattern is given and the saved handbook is valid, so we should trust it.

[Answer]:A 

---

### Q2: Empty rule text
If a rule heading appears at the very end of the handbook with no text after it, should we:
- A) Skip that rule entirely
- **B) Include it with empty text** (recommended - it's still a valid rule heading)
- C) Raise an error
- D) Other (please describe)

**Recommended:** B - The structure is valid even if text is empty.

[Answer]: B 

---

### Q3: Rule ID extraction order in found_rule_ids()
When multiple rule IDs appear in the reply, the order should be:
- **A) The order they first appear in the reply text** (recommended - matches "in the order the reply first names them")
- B) The order of their scores in the search results
- C) Alphabetical order
- D) Other (please describe)

**Recommended:** A - The docstring explicitly says "in the order the reply first names them".

[Answer]: A

---

### Q4: Duplicate rule IDs in reply
If the reply mentions the same rule ID multiple times (e.g., "FIN-001... and later FIN-001 again"), should we:
- **A) Return it only once, at its first position** (recommended - each source appears once)
- B) Return it multiple times
- C) Return it with a count
- D) Other (please describe)

**Recommended:** A - Citations typically show each source once.

[Answer]: A

---

### Q5: Score clamping precision
When calculating score = 1 - distance, if the result is slightly negative (e.g., -0.001 due to floating point) or slightly above 1, should we:
- **A) Clamp it to [0.0, 1.0] range using max(0.0, min(1.0, score))** (recommended - enforces the 0 to 1 guarantee)
- B) Leave it as-is and let it be slightly out of range
- C) Raise an error if out of range
- D) Other (please describe)

**Recommended:** A - The spec says "kept between 0 and 1" so we enforce it.

[Answer]: A 

---

## Assumptions

1. **The saved handbook is valid**: The file `handbook/finance-policy.md` already exists and has been cleaned, so our `split_into_rules()` receives text that matches the expected structure (all rule headings use the RULE_ID_PATTERN).

2. **Chroma returns distance, not similarity**: ChromaDB with cosine distance returns a distance value where 0 means identical and larger values mean more different. Our score converts this to similarity (1 - distance).

3. **TOP_K is already defined**: The constant `TOP_K = 5` in `handbook_search.py` controls how many passages to return; we don't change it.

4. **Case sensitivity for rule IDs**: Rule IDs in the reply are matched case-sensitively (FIN-001 ≠ fin-001) using the given RULE_ID pattern `\b[A-Z]+-\d{3}\b`.

5. **No partial matches**: In `found_rule_ids()`, only complete rule IDs that match the pattern are considered (not "FIN-1" or "FIN-0001").

6. **The search can return fewer than TOP_K results**: If the collection has fewer rules than TOP_K, we return all available results.

7. **Handler integration is complete**: `handler.py` already calls our functions correctly; we don't modify it.
