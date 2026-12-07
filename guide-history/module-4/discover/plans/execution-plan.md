# Module 4: Execution Plan

## Files to Change

### 1. `claim_rules.py` (modify)
Replace the `NotImplementedError` in `decide_claim()` with the full implementation. Add a helper function `_normalize_vendor()` to handle the vendor name normalization (uppercase and collapse consecutive spaces). The main function will:
- Parse the claim's expense date to a `datetime.date` object
- Build a set of (normalized_vendor, date) tuples from `earlier_claims`
- Run the three rule checks in order and collect results
- Apply the decision logic based on which rules passed or failed
- Return the decision dict with checks array

## Tests to Write

No new test files. The locked tests in `tests/test_module4.py` are comprehensive and cover:
- Each rule individually (at limit, over limit, different grades, unknown grade, 30 days, 31 days, duplicate, same vendor different day)
- Decision priority (duplicate wins over deadline)
- Check metadata format
- All pass scenario (approved with AUTO-001)

I will run these tests after implementation to verify correctness.

## Tests to Run After Implementation

1. `uv run pytest tests/test_module4.py` - verify all 11 locked tests pass
2. `uv run pytest` - verify no regression in earlier module tests
3. `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` - verify AUTO-001 approval through the full flow
4. `uv run check.py` - verify code quality (linting, type checking, security)

## What I Will Not Do

- Change any other files (`claim_decision.py`, `tests/test_module4.py`, etc. are given and locked)
- Add additional business logic beyond the three rules
- Add logging, caching, or optimization beyond what's required
- Write additional test files (the locked tests are sufficient)
- Add configuration or feature flags

## Implementation Order

1. Write the `_normalize_vendor()` helper function
2. Implement the duplicate set builder at the start of `decide_claim()`
3. Implement the three rule checks (FIN-001, FIN-003, FIN-008) with their check dicts
4. Implement the decision logic that examines which rules failed
5. Return the properly structured result dict
6. Run all tests and verify

This is one unit of work: a single pure function with a helper.
