# Module 2 Test Report

## Summary

All three functions implemented successfully. All tests pass, the index builds correctly, and the desk answers Finance questions using handbook rules with proper source filtering.

## Test Results

### 1. Unit Tests: `uv run pytest tests/test_module2.py`

**Result:** `6 passed, 1 skipped in 1.36s`

All tests passed:
- ✓ `test_the_handbook_splits_into_its_12_rules` - Verified 12 rules extracted
- ✓ `test_each_rule_has_its_id_title_and_text` - Verified FIN-001 structure and boundaries
- ✓ `test_the_closest_rule_comes_first` - Verified search returns best match first with score > 0.99
- ✓ `test_passages_are_best_first_with_all_their_fields` - Verified descending scores and all fields present
- ✓ `test_only_rule_ids_the_search_found_are_kept` - Verified filtering to found IDs only
- ✓ `test_a_made_up_rule_is_never_shown_as_a_source` - Verified FIN-099 not shown as citation

The live test was skipped (requires RUN_LIVE=1).

### 2. Index Building: `uv run build_index.py`

**Result:** Success

Final output:
```
============================================================
✓ Index building complete!
  - Handbook: handbook\finance-policy.md
  - Index: chroma_data/
  - Rules indexed: 12
============================================================
```

The handbook was downloaded, cleaned, split into 12 rules, embedded with Gemini, and stored in ChromaDB.

### 3. Integration Test: Meal Limit Question

**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:** Success - FIN-001 cited

The response correctly cited FIN-001:
```json
"citations": [
  {
    "id": "FIN-001",
    "title": "Meals",
    "text": "A meal for FinWorks staff only...",
    "source": "FinWorks Finance Policy",
    "score": 0.72
  }
],
"confidence": {
  "level": "verified",
  "score": 0.72
}
```

The reply mentioned both FIN-001 and HR-017, but only FIN-001 appeared in citations because only FIN-001 was in the search results.

### 4. Integration Test: Made-Up Rule Question

**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Result:** Success - No citation for FIN-099

The response correctly showed no citations:
```json
"reply": "The handbook doesn't cover rule FIN-099. Please ask the Finance team.",
"confidence": {
  "level": "unsure",
  "score": 0.75,
  "note": "The answer cites no handbook rule."
}
```

The `citations` field is absent, confirming FIN-099 was filtered out.

### 5. Code Quality: `uv run check.py`

**Result:** `8/8 checks passed`

All checks passed:
- ✓ All .env settings have values
- ✓ GET / returns the chat page
- ✓ GET /api/employees returns staff list
- ✓ POST /api/chat returns reply, steps, usage
- ✓ Gemini answers test question
- ✓ LangSmith tracing is configured
- ✓ handle() returns a reply
- ✓ Handbook index exists

## Success Criteria Verification

1. ✅ **`uv run pytest tests/test_module2.py` passes** - "6 passed, 1 skipped in 1.36s"
2. ✅ **`uv run build_index.py` ends with "Rules indexed: 12"** - Confirmed in output
3. ✅ **Meal question cites FIN-001** - Only FIN-001 shown in citations
4. ✅ **FIN-099 question shows no citation** - Citations field absent
5. ✅ **`uv run check.py` passes every line** - "8/8 checks passed"

## Implementation Summary

Three functions implemented:

1. **`split_into_rules()`** - Uses `RULE_ID_PATTERN.finditer()` to find headings, extracts text between consecutive headings, returns list of dicts with rule_id, title, text, and full_content.

2. **`search()`** - Uses `embed_question()` and `open_collection()`, queries ChromaDB for TOP_K nearest neighbors, calculates score as `1 - distance` clamped to [0, 1], returns passages with metadata and scores.

3. **`found_rule_ids()`** - Builds a set of found IDs from passages, uses `RULE_ID.findall()` on the reply, filters to keep only IDs in the passages set, deduplicates at first occurrence.

All functions follow the requirements exactly, and the desk now answers Finance questions from the handbook with verified sources only.
