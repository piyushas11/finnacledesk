# Test Report - Module 2

## Unit Tests

**Command:** `uv run pytest tests/test_module2.py`

**Result:**
```
......s                                                                                                    [100%]
6 passed, 1 skipped in 1.07s
```

**Status:** ✅ All 5 non-live tests passed (1 live test skipped as expected)

**Tests passed:**
1. `test_the_handbook_splits_into_its_12_rules` - Verified 12 rules extracted
2. `test_each_rule_has_its_id_title_and_text` - Verified FIN-001 structure and boundaries
3. `test_the_closest_rule_comes_first` - Verified score calculation and ordering
4. `test_passages_are_best_first_with_all_their_fields` - Verified score range [0, 1] and fields
5. `test_only_rule_ids_the_search_found_are_kept` - Verified filtering logic
6. `test_a_made_up_rule_is_never_shown_as_a_source` - Verified hallucination prevention

---

## Index Building

**Command:** `uv run build_index.py`

**Result:**
```
2026-12-12 16:37:16,529 - __main__ - INFO - ✓ Index building complete!
2026-12-12 16:37:16,529 - __main__ - INFO -   - Handbook: handbook\finance-policy.md
2026-12-12 16:37:16,529 - __main__ - INFO -   - Index: chroma_data/
2026-12-12 16:37:16,529 - __main__ - INFO -   - Rules indexed: 12
```

**Status:** ✅ Index built successfully with 12 rules

---

## CLI Integration Test - Valid Rule

**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:**
```json
{
  "reply": "Based on the FinWorks handbook, your meal limit depends on your grade...\n\n*(Reference: FIN-001)*",
  "citations": [
    {
      "id": "FIN-001",
      "title": "Meals",
      "score": 0.71
    }
  ],
  "confidence": {
    "level": "verified",
    "score": 0.71
  }
}
```

**Status:** ✅ FIN-001 correctly cited, confidence "verified"

---

## CLI Integration Test - Hallucinated Rule

**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Result:**
```json
{
  "reply": "The provided handbook passages do not contain a rule with the ID FIN-099...",
  "confidence": {
    "level": "unsure",
    "score": 0.75,
    "note": "The answer cites no handbook rule."
  }
}
```

**Status:** ✅ FIN-099 NOT in citations (no "citations" field), confidence "unsure"

---

## Full System Check

**Command:** `uv run check.py`

**Result:**
```
Results: 8/8 checks passed

✓ All checks passed! FinnacleDesk is ready to use.
```

**Status:** ✅ All system checks passed, including "Handbook Index (Module 2)"

---

## Summary

All tests pass. The three functions correctly:
1. Split the handbook into 12 rules with accurate boundaries
2. Search by semantic similarity and return scores in [0, 1]
3. Filter out hallucinated rule IDs like FIN-099

The RAG system is working as specified.
