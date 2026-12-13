# Code Generation Plan - Module 2

## Implementation Steps

### Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all rule heading positions
- [x] Store matches in a list to calculate text boundaries
- [x] Loop through matches, extracting `rule_id` (group 1) and `title` (group 2)
- [x] For each rule, determine text span: from end of current heading to start of next (or end of document)
- [x] Strip whitespace from extracted text
- [x] Build `full_content` as `f"{rule_id} {title}\n\n{text}"`
- [x] Return list of dicts with keys: `rule_id`, `title`, `text`, `full_content`

**Verification:** Run `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules` and `test_each_rule_has_its_id_title_and_text`

---

### Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get the query embedding vector
- [x] Call `open_collection()` to get the ChromaDB collection
- [x] Query collection: `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Extract results from query response (ids, distances, metadatas)
- [x] Loop through results and build passage dicts with:
  - `rule_id`, `title`, `text`, `source` from metadata
  - `score = max(0.0, min(1.0, 1.0 - distance))` (clamped to [0, 1])
- [x] Return the list (already sorted by ChromaDB in ascending distance order = descending score order)

**Verification:** Run `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first` and `test_passages_are_best_first_with_all_their_fields`

---

### Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Use `RULE_ID.findall(reply)` to extract all rule IDs from the reply text
- [x] Build set of valid IDs: `valid_ids = {p["rule_id"] for p in passages}`
- [x] Filter reply IDs to keep only those in `valid_ids`
- [x] Remove duplicates while preserving order (use dict.fromkeys() or manual tracking)
- [x] Return filtered list of rule IDs

**Verification:** Run `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept` and `test_a_made_up_rule_is_never_shown_as_a_source`

---

### Step 4: Build the handbook index
- [x] Run `uv run build_index.py`
- [x] Verify output ends with "Rules indexed: 12"
- [x] Check that `chroma_data/` directory is created

**Verification:** Index builds successfully and reports 12 rules

---

### Step 5: Run all unit tests
- [x] Run `uv run pytest tests/test_module2.py`
- [x] Verify all 5 non-live tests pass (live test skipped)
- [x] Check test output for any warnings or errors

**Verification:** Test summary shows "5 passed, 1 skipped"

---

### Step 6: Test via CLI - valid rule
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify response includes citations for FIN-001
- [x] Check that only rules mentioned in the reply appear in citations

**Verification:** FIN-001 appears in citations, all cited rules are mentioned in reply

---

### Step 7: Test via CLI - hallucinated rule
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify FIN-099 does not appear in citations (even if Gemini mentions it)
- [x] Check confidence level indicates "unsure" or similar

**Verification:** FIN-099 not in citations list

---

### Step 8: Run full system check
- [x] Run `uv run check.py`
- [x] Verify all checks pass, including "Handbook Index (Module 2)"
- [x] Check for any FAIL messages

**Verification:** Output shows "8/8 checks passed" and "✓ All checks passed!"

---

### Step 9: Optional - Run live test with real API
- [ ] Set environment variable: `$env:RUN_LIVE="1"` (PowerShell)
- [ ] Run `uv run pytest tests/test_module2.py::test_live_the_meal_question_finds_fin_001`
- [ ] Verify FIN-001 is in top 3 results for "What is my meal limit?"
- [ ] Unset variable: `Remove-Item Env:RUN_LIVE`

**Verification:** Live test passes with real Gemini API

---

## Implementation Notes

**ChromaDB query response structure:**
```python
{
    'ids': [['FIN-003', 'FIN-009', ...]],      # nested list
    'distances': [[0.05, 0.3, ...]],            # nested list
    'metadatas': [[{...}, {...}, ...]],         # nested list of dicts
    'documents': [[...]]                        # nested list (we don't use this)
}
```
Access with: `ids[0]`, `distances[0]`, `metadatas[0]`

**Score calculation:**
- ChromaDB returns cosine distance (0 = identical, 2 = opposite)
- Convert to similarity: `score = 1.0 - distance`
- Clamp to valid range: `max(0.0, min(1.0, score))`
- Best match has score near 1.0, poor match near 0.0

**Rule ID order preservation:**
```python
# Method: use dict.fromkeys() to remove duplicates while preserving order
found_in_order = list(dict.fromkeys(filtered_ids))
```

**Text boundary calculation:**
When rule i is at position `matches[i].end()` and rule i+1 at `matches[i+1].start()`:
```python
text = handbook_text[matches[i].end():matches[i+1].start()].strip()
```
Last rule: `text = handbook_text[matches[-1].end():].strip()`
