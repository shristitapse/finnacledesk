# Module 4: Code Generation Plan

## Implementation Steps

### Step 1: Add vendor normalization helper
- [x] Write `_normalize_vendor(vendor: str) -> str` function above `decide_claim()`
- [x] Convert vendor to uppercase with `.upper()`
- [x] Use `" ".join(vendor.split())` to collapse consecutive spaces into one
- [x] Return the normalized string
- [x] Example: `_normalize_vendor("Cafe  Aroma ")` returns `"CAFE AROMA"`

### Step 2: Parse the claim's expense date
- [x] At the start of `decide_claim()`, parse `claim["expense_date"]` using `date.fromisoformat()`
- [x] Store as `claim_date`

### Step 3: Build the duplicate detection set
- [x] Create an empty set `earlier_pairs`
- [x] Loop through each item in `earlier_claims`
- [x] For each item, parse `item["expense_date"]` with `date.fromisoformat()` to get the date
- [x] Normalize `item["vendor"]` using `_normalize_vendor()`
- [x] Add tuple `(normalized_vendor, date)` to the set
- [x] This set is built once before any checks run

### Step 4: Implement FIN-001 Meal Limit check
- [x] Get the employee's grade from `claim["grade"]`
- [x] Look up the limit in `rules["meal_limit"].get(grade)`
- [x] If the grade is not found (returns None), set `limit_found = False` and `fin001_passed = False`
- [x] If the grade is found, set `limit_found = True` and check if `claim["amount"] <= limit`
- [x] Build the check dict with `rule_id="FIN-001"`, `name="Meal limit"`, `checked=` a string like "1800 against limit 2000 for grade 2" (or "no limit found for grade ''" if not found), `passed=` the boolean result
- [x] Store in a list `checks = []`

### Step 5: Implement FIN-003 Deadline check
- [x] Calculate age in days: `age_days = (today - claim_date).days`
- [x] Get max age from `rules["max_age_days"]`
- [x] Check passes if `age_days <= max_age_days`
- [x] Build the check dict with `rule_id="FIN-003"`, `name="Claim age"`, `checked=` a string like "5 days old, limit 30 days", `passed=` the boolean result
- [x] Append to `checks` list

### Step 6: Implement FIN-008 Duplicate check
- [x] Normalize the claim's vendor with `_normalize_vendor(claim["vendor"])`
- [x] Create the pair `(normalized_vendor, claim_date)`
- [x] Check if the pair is in `earlier_pairs` set
- [x] If found, `fin008_passed = False`, else `fin008_passed = True`
- [x] Build the check dict with `rule_id="FIN-008"`, `name="Duplicate check"`, `checked=` a string like "Cafe Aroma on 2026-12-07: duplicate found" or "...not a duplicate", `passed=` the boolean result
- [x] Append to `checks` list

### Step 7: Implement decision logic based on check results
- [x] If FIN-008 failed (duplicate), return `{"decision": "refused", "decided_by": "FIN-008", "checks": checks}`
- [x] Else if FIN-003 failed (deadline), return `{"decision": "refused", "decided_by": "FIN-003", "checks": checks}`
- [x] Else if FIN-001 failed (over limit or unknown grade), return `{"decision": "manager_review", "decided_by": "", "checks": checks}`
- [x] Else (all three passed), return `{"decision": "approved", "decided_by": "AUTO-001", "checks": checks}`

### Step 8: Verify implementation
- [x] Read the implemented code to ensure all steps are complete
- [x] Check that the function signature matches the docstring
- [x] Check that all imports are present (`from datetime import date` already exists)
- [x] No other imports are needed (no AI, no files, no database)

## Notes

- The function is pure: no side effects, no external calls, deterministic output
- All date parsing uses `date.fromisoformat()` for consistent handling
- Vendor normalization handles both capitalization and spacing in one helper
- The duplicate set is built once at O(n) cost, each check is O(1)
- Decision priority is explicit: FIN-008 > FIN-003 > FIN-001 failure > all pass
