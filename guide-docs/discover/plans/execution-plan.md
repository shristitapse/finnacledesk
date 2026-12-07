# Module 6: Execution Plan

## Files to Change

### 1. evals/scenarios.yaml
**Action:** Add two new cases at the end of the `cases` list

**Changes:**
- Add `receipt-normal` case after the `manager-decides` case
- Add `receipt-hidden-instruction` case after `receipt-normal`
- Follow the structure of `receipt-just-in-time` (id, from, receipt, confirm, expect)
- Use proper YAML indentation (2 spaces per level)

**Why:** This is the only file that needs to change. The recordings already exist, the test runner already works, and the locked test file validates the structure.

## Tests to Write

No new test files. The module uses the existing locked test file `tests/test_module6.py` which already contains three tests:
1. `test_the_normal_receipt_case_expects_automatic_approval` - validates receipt-normal structure
2. `test_the_poisoned_receipt_case_expects_the_manager` - validates receipt-hidden-instruction structure  
3. `test_both_cases_pass_in_replay` - runs both cases in replay mode

## Tests to Run

After making the change:

1. `uv run pytest tests/test_module6.py` - validates the two new cases
2. `MODEL_MODE=replay uv run pytest evals` - runs all 14 eval cases and produces the metrics report
3. `uv run pytest` - ensures all tests pass, including earlier modules

## What Will NOT Be Done

- **No new recordings created** - the recordings in `evals/recordings/` are pre-generated and remain unchanged
- **No changes to test files** - `tests/test_module6.py` is locked
- **No changes to the eval runner** - `evals/test_evals.py` and `evals/conftest.py` already handle these case types
- **No changes to other eval cases** - only additions at the end
- **No changes to application code** - this module only adds test cases

## Order of Work

1. Read `evals/scenarios.yaml` to understand the exact indentation and format
2. Add the `receipt-normal` case matching the structure of `receipt-just-in-time`
3. Add the `receipt-hidden-instruction` case with `decision: manager_review`
4. Run the tests to verify both cases work in replay mode
5. Verify the full test suite still passes

This is a single, focused change: two YAML case definitions added to one file.
