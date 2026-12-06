# Module 2: Code Generation Plan

## Step 1: Implement `split_into_rules()` in build_index.py
- [x] Read the existing function signature and docstring
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all heading matches
- [x] Convert matches to a list to access positions
- [x] Loop through matches with index to calculate text boundaries
- [x] For each rule, extract text from end of its heading line to start of next heading
- [x] Strip whitespace from the extracted text
- [x] Build dict with `rule_id`, `title`, `text`, and `full_content`
- [x] Return the list of rule dicts

## Step 2: Run test to verify split_into_rules()
- [x] Run `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules -v`
- [x] Run `uv run pytest tests/test_module2.py::test_each_rule_has_its_id_title_and_text -v`
- [x] Verify both pass

## Step 3: Implement `search()` in handbook_search.py
- [x] Read the existing function signature and docstring
- [x] Call `embed_question(question)` to get the query vector
- [x] Call `open_collection()` to get the Chroma collection
- [x] Query the collection with `collection.query(query_embeddings=[vector], n_results=TOP_K)`
- [x] Extract `ids`, `distances`, and `metadatas` from the result
- [x] Build result list by iterating through the returned data
- [x] For each passage, extract metadata fields and calculate score as `max(0, min(1, 1 - distance))`
- [x] Return the list of passage dicts

## Step 4: Run tests to verify search()
- [x] Run `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first -v`
- [x] Run `uv run pytest tests/test_module2.py::test_passages_are_best_first_with_all_their_fields -v`
- [x] Verify both pass

## Step 5: Implement `found_rule_ids()` in handbook_search.py
- [x] Read the existing function signature and docstring
- [x] Build a set of rule IDs from the passages list for O(1) lookup
- [x] Use `RULE_ID.findall(reply)` to extract all rule IDs from the reply text
- [x] Create an empty result list and a seen set for deduplication
- [x] Loop through found IDs, keeping only those in passages set and not yet seen
- [x] Add to result list and mark as seen
- [x] Return the filtered list

## Step 6: Run tests to verify found_rule_ids()
- [x] Run `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept -v`
- [x] Run `uv run pytest tests/test_module2.py::test_a_made_up_rule_is_never_shown_as_a_source -v`
- [x] Verify both pass

## Step 7: Run all Module 2 tests
- [x] Run `uv run pytest tests/test_module2.py -v`
- [x] Verify all tests pass except the live test (which is skipped)
- [x] Quote the summary line showing number of tests passed/skipped

## Step 8: Build the index
- [x] Run `uv run build_index.py`
- [x] Verify it completes successfully
- [x] Verify the output ends with "Rules indexed: 12"
- [x] Quote the final output lines

## Step 9: Test through ask.py with meal question
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify the response cites FIN-001
- [x] Verify the citations list only contains FIN-001 or other rules mentioned in the reply
- [x] Quote relevant portions of the output

## Step 10: Test through ask.py with made-up rule
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify no citation for FIN-099 appears in the output
- [x] Quote relevant portions showing no FIN-099 citation

## Step 11: Run check.py
- [x] Run `uv run check.py`
- [x] Verify every line shows PASS
- [x] Quote the output

## Step 12: Write test report
- [x] Create a brief test report summarizing all test results
- [x] Include actual quoted output from each test run
- [x] Confirm all success criteria are met
