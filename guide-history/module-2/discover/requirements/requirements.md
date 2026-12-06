# Module 2 Requirements: RAG over the Handbook

## Goal

Enable FinnacleDesk to answer Finance questions using the company handbook instead of Gemini's general knowledge. The desk searches the handbook for relevant rules, provides them as context to Gemini, and shows only rules that were actually found as sources—never made-up rule IDs like FIN-099.

## Functional Requirements

### FR1: Split handbook into searchable rules
The `split_into_rules()` function in `build_index.py` must parse the cleaned handbook text and return a list of rule dictionaries. Each rule has:
- `rule_id`: extracted from the heading (e.g., "FIN-001")
- `title`: extracted from the heading (e.g., "Meals")
- `text`: the rule's content from after its heading until the next heading (or end of file), with leading/trailing whitespace stripped
- `full_content`: formatted as `f"{rule_id} {title}\n\n{text}"` for embedding

The function uses the given `RULE_ID_PATTERN` regex which matches headings like `### **FIN-001 Meals**`.

**Testing:** `test_the_handbook_splits_into_its_12_rules()` checks that 12 rules are returned with valid IDs. `test_each_rule_has_its_id_title_and_text()` verifies FIN-001 has correct fields and that its text doesn't include the next rule (FIN-003).

### FR2: Search handbook by semantic similarity
The `search()` function in `handbook_search.py` must find the TOP_K (5) closest handbook passages to a question, ranked best-match-first. Each returned passage includes:
- `rule_id`, `title`, `text`, `source`: from Chroma metadata
- `score`: similarity from 0 (unrelated) to 1 (identical meaning), calculated as `1 - cosine_distance` and clamped to [0, 1]

The function uses the given `embed_question()` to convert the question to a vector and `open_collection()` to access the Chroma index.

**Testing:** `test_the_closest_rule_comes_first()` verifies the fake embedder points at FIN-003, which appears first with score > 0.99. `test_passages_are_best_first_with_all_their_fields()` checks descending scores, all fields present, and ≤ TOP_K results. The live test checks that "What is my meal limit?" finds FIN-001 in the top 3.

### FR3: Filter citations to actually-found rules only
The `found_rule_ids()` function in `handbook_search.py` must extract rule IDs from Gemini's reply text and return only those that the search actually found, in the order the reply first mentions them. This is plain Python using regex—no AI call.

If a rule ID appears multiple times in the reply, it appears once in the output (at first occurrence). Made-up IDs like FIN-099 that don't appear in the passages list are never returned.

**Testing:** `test_only_rule_ids_the_search_found_are_kept()` verifies that when passages contain FIN-001 and FIN-003, but the reply mentions "FIN-099 and FIN-001", only FIN-001 is returned. `test_a_made_up_rule_is_never_shown_as_a_source()` confirms handler.py uses this function to show only FIN-001 as a citation when the reply also mentions FIN-099.

## Guardrails

### G1: No hallucinated sources
The desk must never show a rule ID as a source unless the search actually found that rule. This prevents the finance team from wasting time looking up non-existent or irrelevant rules.

**How enforced:** `found_rule_ids()` filters the reply's mentioned IDs against the passages list. Only IDs present in `passages` are returned. `handler.py` uses this filtered list to build citations.

**Testing:** The test with FIN-099 (a made-up ID) verifies it never appears in citations even when Gemini mentions it.

### G2: Preserve rule boundaries
When splitting the handbook, each rule's text must stop at the next rule's heading, not swallow it. This ensures each passage represents exactly one rule.

**How enforced:** `split_into_rules()` uses regex to find heading positions, then slices text between consecutive headings.

**Testing:** `test_each_rule_has_its_id_title_and_text()` checks that FIN-001's text contains "2,500" (from its own content) but not "FIN-003" (the next rule's ID).

### G3: Accurate similarity scoring
Search scores must reflect true semantic similarity, with 1.0 for identical meaning and 0.0 for completely unrelated content. Scores stay within [0, 1] even if floating-point errors occur.

**How enforced:** Score is `max(0, min(1, 1 - distance))`, clamping to the valid range.

**Testing:** The fake embedder test expects score > 0.99 for a perfect match (same vector direction).

### G4: Respect index availability
If the Chroma index hasn't been built, the given `open_collection()` raises a clear error asking to run `build_index.py`. The search functions don't catch this error, so it surfaces immediately.

**How enforced:** `open_collection()` checks if `CHROMA_DATA_DIR` exists and raises `FileNotFoundError` with a helpful message if not. `search()` doesn't wrap this in a try/except.

**Testing:** Implicit in the workflow—`build_index.py` must run successfully before search works.

## Success Criteria

All tests in `tests/test_module2.py` pass (live test skipped without RUN_LIVE=1). Running `build_index.py` ends with "Rules indexed: 12". The ask.py meal question cites FIN-001, and the FIN-099 question shows no citation. `check.py` passes every line.
