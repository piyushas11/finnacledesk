# Requirements - Module 2: RAG over the Handbook

## Goal

Enable FinnacleDesk to answer Finance policy questions using the company handbook instead of Gemini's general knowledge. The desk searches for relevant handbook rules, provides them as context to Gemini, and shows only real rules (ones the search actually found) as sources. This prevents hallucinated rule IDs like FIN-099 from appearing as citations.

## Functional Requirements

### FR1: Split handbook into searchable rules
**What:** Parse the Finance handbook into 12 separate rules, each identified by its rule ID (e.g., FIN-001, AUTO-001).

**How:** Use the given `RULE_ID_PATTERN` regex to find headings like `### **FIN-001 Meals**`. Extract the rule ID (FIN-001), title (Meals), and text (everything from the end of this heading until the next heading or end of document).

**Test:** `test_the_handbook_splits_into_its_12_rules()` and `test_each_rule_has_its_id_title_and_text()` pass. Running `uv run build_index.py` outputs "Rules indexed: 12".

---

### FR2: Search handbook by semantic similarity
**What:** Given a question, return the 5 most relevant handbook passages, ranked by how closely their meaning matches the question.

**How:** Convert the question to an embedding vector using Gemini's embedding model (task type: RETRIEVAL_QUERY). Query the ChromaDB collection (which stores rule embeddings with cosine distance metric). Return the top 5 results with scores from 0 to 1, where score = 1 - cosine_distance, clamped to [0.0, 1.0].

**Test:** `test_the_closest_rule_comes_first()` passes (the most similar rule has the highest score, near 1.0). `test_passages_are_best_first_with_all_their_fields()` passes (results are sorted descending by score, all scores in [0, 1], all required fields present). `uv run ask.py "What is my meal limit?" --as E012` returns passages including FIN-001.

---

### FR3: Show only verified rule IDs as sources
**What:** Extract rule IDs that Gemini mentions in its reply, but show as citations only those IDs that the search actually found. This prevents hallucinated rules from appearing as sources.

**How:** Use regex `\b[A-Z]+-\d{3}\b` to find all rule IDs in the reply text. Filter to keep only IDs present in the search passages. Return them in the order they first appear in the reply (each ID once, even if mentioned multiple times).

**Test:** `test_only_rule_ids_the_search_found_are_kept()` passes (made-up FIN-099 is filtered out). `test_a_made_up_rule_is_never_shown_as_a_source()` passes (handler's response citations exclude hallucinated IDs). `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099.

---

## Guardrails

### G1: No hallucinated sources
**Risk:** Gemini might invent plausible-sounding rule IDs (e.g., FIN-099) that don't exist in the handbook. If shown as sources, this misleads users and breaks trust.

**Enforcement:** `found_rule_ids()` acts as a filter: it only returns rule IDs that appear in both the reply AND the search results. The handler uses this filtered list to build citations. Code never shows a source without verifying it was in the search results.

**Test:** `test_a_made_up_rule_is_never_shown_as_a_source()` - when reply mentions FIN-099 but search only found FIN-001, citations show only FIN-001.

---

### G2: Accurate rule boundaries
**Risk:** If rule text includes the next rule's content, users get wrong information (e.g., FIN-001 showing FIN-003's deadline).

**Enforcement:** `split_into_rules()` stops each rule's text exactly at the next heading. Use `finditer()` to get all heading positions, then slice text between consecutive headings. The last rule's text runs to the end of the document.

**Test:** `test_each_rule_has_its_id_title_and_text()` - FIN-001's text contains "2,500" (its own limit) but not "FIN-003" (the next rule).

---

### G3: Valid score range
**Risk:** Floating-point arithmetic might produce scores slightly below 0 or above 1, causing unexpected behavior in confidence calculations or UI display.

**Enforcement:** Clamp the calculated score using `max(0.0, min(1.0, score))` before returning it.

**Test:** `test_passages_are_best_first_with_all_their_fields()` - all scores satisfy `0.0 <= score <= 1.0`.

---

## How Requirements Will Be Tested

1. **Unit tests (locked):** `uv run pytest tests/test_module2.py` must pass all non-live tests (5 tests). These use a fake embedder and throwaway index, so no API key needed.

2. **Index building:** `uv run build_index.py` must complete successfully and output "Rules indexed: 12" at the end.

3. **CLI integration tests:**
   - `uv run ask.py "What is my meal limit?" --as E012` - reply cites FIN-001, citations list only rules mentioned in reply
   - `uv run ask.py "What does rule FIN-099 say?" --as E012` - citations empty or exclude FIN-099

4. **Full system check:** `uv run check.py` must report all checks PASS, including "Handbook Index (Module 2)".

5. **Live search (optional):** Setting `RUN_LIVE=1` runs `test_live_the_meal_question_finds_fin_001()` which verifies the real index with your API key.
