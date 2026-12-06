# Module 2 Execution Plan

## Files to Change

### 1. `build_index.py` - Implement `split_into_rules()`
**What:** Fill the `split_into_rules()` function that parses cleaned handbook text into individual rules.

**How:** 
- Use `RULE_ID_PATTERN.finditer()` to find all heading matches (each match has rule_id in group 1, title in group 2)
- For each match, extract text from the end of the heading line to the start of the next heading (or end of file)
- Strip leading/trailing whitespace from the text
- Build the dict with `rule_id`, `title`, `text`, and `full_content = f"{rule_id} {title}\n\n{text}"`
- Return the list of rule dicts in handbook order

**Why this order:** This must work first because `build_index.py` needs it to create the Chroma index that the search functions will use.

---

### 2. `handbook_search.py` - Implement `search()`
**What:** Fill the `search()` function that finds the TOP_K closest passages to a question.

**How:**
- Call `embed_question(question)` to get the question's vector
- Call `open_collection()` to get the Chroma collection
- Call `collection.query(query_embeddings=[vector], n_results=TOP_K)` to get nearest neighbors
- Extract `ids`, `distances`, and `metadatas` from the query result
- For each result, build a dict with metadata fields (`rule_id`, `title`, `text`, `source`) plus `score = max(0, min(1, 1 - distance))`
- Return the list in the order Chroma returned them (already best-first)

**Why this order:** This comes after split_into_rules because we need the index built before we can test search.

---

### 3. `handbook_search.py` - Implement `found_rule_ids()`
**What:** Fill the `found_rule_ids()` function that extracts rule IDs from the reply text, keeping only those the search found.

**How:**
- Build a set of rule IDs from the passages list for fast lookup
- Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in the reply
- Iterate through the found IDs, keeping only those in the passages set
- Use a seen set to deduplicate, keeping first occurrence only
- Return the filtered list in order

**Why this order:** This is independent of search() but requires the passages structure to be clear, so it comes last.

---

## Tests to Write

No new test files needed. The locked `tests/test_module2.py` already covers:
- Splitting into 12 rules with correct structure
- Search returning closest passages with scores
- Filtering to only found rule IDs
- Handler integration with made-up FIN-099

I will run these tests after implementing each function to verify correctness.

---

## What Will NOT Be Done

- **No changes to given helpers:** `open_collection()`, `embed_question()`, `embed_passages()`, `build_index()`, `download_handbook()`, `clean_markdown()` remain untouched
- **No handler changes:** `handler.py` already has the integration logic
- **No UI changes:** The web interface already displays citations
- **No test file changes:** `tests/test_module2.py` is locked
- **No version changes:** `chromadb` stays at 1.5.9 as pinned
- **No additional features:** Focus only on the three required functions

The scope is strictly limited to filling in the three `NotImplementedError` functions.

---

## Implementation Order Summary

1. Implement `split_into_rules()` in `build_index.py`
2. Implement `search()` in `handbook_search.py`  
3. Implement `found_rule_ids()` in `handbook_search.py`
4. Run all tests and verify success criteria
