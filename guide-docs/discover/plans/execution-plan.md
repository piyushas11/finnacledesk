# Execution Plan - Module 2

## Scope

This module implements three functions to enable RAG (retrieval-augmented generation) over the Finance handbook. The desk will search for relevant rules and show only verified sources.

## Files to Change

### 1. `build_index.py` - Add rule splitting logic
**Function:** `split_into_rules(text: str) -> list[dict]`

**Changes:**
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings in the handbook
- For each match, extract rule_id (group 1) and title (group 2)
- Calculate text boundaries: from end of current heading to start of next heading (or end of document)
- Return list of dicts with keys: `rule_id`, `title`, `text`, `full_content`

**Why:** This creates the searchable passages that will be embedded and stored in ChromaDB. Each passage represents one complete rule.

---

### 2. `handbook_search.py` - Add search function
**Function:** `search(question: str) -> List[dict]`

**Changes:**
- Call `embed_question(question)` to get the question's vector
- Call `open_collection()` to get the ChromaDB collection
- Use `collection.query(query_embeddings=[embedding], n_results=TOP_K)` to find closest passages
- For each result, build a dict with metadata fields plus `score = max(0.0, min(1.0, 1.0 - distance))`
- Return list sorted by score descending (best match first)

**Why:** This finds the handbook rules most relevant to the user's question using semantic similarity (cosine distance in embedding space).

---

### 3. `handbook_search.py` - Add rule ID verification
**Function:** `found_rule_ids(reply: str, passages: List[dict]) -> List[str]`

**Changes:**
- Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in Gemini's reply
- Build a set of rule IDs from passages: `{p["rule_id"] for p in passages}`
- Filter the reply's IDs to keep only those in the passages set
- Preserve order and remove duplicates (keep first occurrence of each ID)
- Return the filtered, ordered list

**Why:** This prevents hallucinated rule IDs from appearing as sources. Only rules the search actually found can be cited.

---

## Files NOT Changed

These files are given and work correctly:
- `build_index.py`: download, cleaning, embedding, storing (only `split_into_rules()` is ours)
- `handbook_search.py`: `open_collection()`, `embed_question()` (given helpers)
- `handler.py`: integration logic that calls our search functions
- `main.py`: FastAPI server
- `ui/`: web interface
- `tests/test_module2.py`: locked test file
- `check.py`, `ask.py`: CLI tools

---

## Tests to Write

No new test files needed. The locked tests in `tests/test_module2.py` cover all requirements:
- `test_the_handbook_splits_into_its_12_rules()` - verifies FR1
- `test_each_rule_has_its_id_title_and_text()` - verifies FR1 & G2
- `test_the_closest_rule_comes_first()` - verifies FR2
- `test_passages_are_best_first_with_all_their_fields()` - verifies FR2 & G3
- `test_only_rule_ids_the_search_found_are_kept()` - verifies FR3
- `test_a_made_up_rule_is_never_shown_as_a_source()` - verifies FR3 & G1
- `test_live_the_meal_question_finds_fin_001()` - optional live integration test

---

## What We Will NOT Do

- ❌ Modify the handbook download or cleaning logic
- ❌ Change the embedding model or task types
- ❌ Alter ChromaDB settings (cosine distance, collection name)
- ❌ Modify `handler.py`, `main.py`, or the UI
- ❌ Change the locked test file
- ❌ Add new configuration or environment variables
- ❌ Implement caching, pagination, or advanced search features

---

## Implementation Order

1. **First:** `split_into_rules()` in `build_index.py`
   - Run the splitting logic and verify 12 rules are found
   - Check that FIN-001 text stops before FIN-003

2. **Second:** `search()` in `handbook_search.py`
   - Implement the query logic with score calculation
   - Verify scores are in [0, 1] and results are sorted

3. **Third:** `found_rule_ids()` in `handbook_search.py`
   - Implement the filtering logic
   - Verify hallucinated IDs are removed

4. **Finally:** Integration testing
   - Build the index: `uv run build_index.py`
   - Run all tests: `uv run pytest tests/test_module2.py`
   - Test via CLI: `uv run ask.py "What is my meal limit?" --as E012`
   - Full check: `uv run check.py`

---

## Success Criteria

✅ All 5 non-live tests pass  
✅ Index builds with "Rules indexed: 12"  
✅ CLI queries cite correct rules  
✅ Hallucinated FIN-099 never appears as a source  
✅ All `check.py` validations pass
