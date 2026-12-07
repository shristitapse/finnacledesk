# Module 4: Requirements - decide_claim()

## Goal

Implement `decide_claim()` in `claim_rules.py` to decide whether a confirmed expense claim is approved, refused, or needs manager review, using three business rules in plain Python. This function must be pure—no AI calls, no file access, no database queries, no system clock—so it's predictable and easy to test.

## Functional Requirements

### FR1: Check FIN-001 Meal Limit by Grade
The claim amount must be at or under the meal limit for the employee's grade. The limits come from `rules["meal_limit"]` (grade "1": ₹1500, grade "2": ₹2000, grade "3": ₹2500). If the grade is empty or not in the meal_limit dictionary, the check fails. If the amount exceeds the limit, the check fails.

**Test:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`

### FR2: Check FIN-003 Deadline (30 days)
The claim must be filed within `rules["max_age_days"]` calendar days of the expense date. Parse both `claim["expense_date"]` and `today` as `datetime.date` objects. Calculate the age as `(today - expense_date).days`. If age is 30 or less, the check passes. If age is 31 or more, the check fails and the claim is refused with `decided_by="FIN-003"`.

**Test:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`

### FR3: Check FIN-008 Duplicate Detection
Refuse the claim if an earlier claim has the same vendor and expense date. Build a set of `(normalized_vendor, date)` pairs from `earlier_claims` once at the start. Normalize vendors by converting to uppercase and collapsing multiple consecutive spaces to one (e.g., "Cafe  Aroma" becomes "CAFE AROMA"). Parse all expense dates to `datetime.date` objects. If the new claim's `(normalized_vendor, date)` pair is in the set, the check fails and the claim is refused with `decided_by="FIN-008"`.

**Test:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`

### FR4: Decision Logic and Priority
Check all three rules in order (FIN-001, FIN-003, FIN-008) and collect their results. Then decide the outcome:
- If FIN-008 fails (duplicate), return `{"decision": "refused", "decided_by": "FIN-008"}`.
- Else if FIN-003 fails (deadline), return `{"decision": "refused", "decided_by": "FIN-003"}`.
- Else if FIN-001 fails (over limit or unknown grade), return `{"decision": "manager_review", "decided_by": ""}`.
- Else if all three pass, return `{"decision": "approved", "decided_by": "AUTO-001"}`.

Duplicates take priority over deadline failures (a claim that is both duplicate and late is refused as FIN-008).

**Test:** `test_a_duplicate_wins_over_the_deadline`, `test_a_claim_that_passes_all_three_rules_is_approved`

### FR5: Check Metadata
Return a `"checks"` array with one entry per rule, in order: FIN-001, FIN-003, FIN-008. Each check is a dict with:
- `"rule_id"`: the rule identifier (e.g., "FIN-001")
- `"name"`: a short description (e.g., "Meal limit")
- `"checked"`: a short, factual statement of what was compared (e.g., "2600 against limit 2500 for grade 3")
- `"passed"`: True or False

All three checks are always present, even when the outcome is refusal or manager review.

**Test:** `test_each_check_says_what_was_compared`

## Guardrails (what must never happen)

### GR1: No External Dependencies
`decide_claim()` must not call an AI model, read files, query a database, or access the system clock. Everything it needs arrives as function arguments. This isolation means the function can't be fooled by prompt injection or poisoned data in external systems, and it's trivial to test with known inputs.

**Enforcement:** The function signature accepts only `claim`, `rules`, `earlier_claims`, and `today`. No imports of `os`, `pathlib`, `sqlite3`, `requests`, or AI client libraries. The locked tests run without any keys, files, or database setup.

**Test:** All tests in `test_module4.py` pass without needing `.env`, data files, or a running database.

### GR2: Never Auto-Approve Ambiguous Cases
If the employee's grade is unknown or not in the meal_limit dictionary, the claim goes to `manager_review`, never to `approved`. If the amount exceeds the limit, the claim goes to `manager_review`, never to `approved`. Only claims that clearly pass all three rules are approved.

**Enforcement:** The decision logic checks if `claim["grade"]` is in `rules["meal_limit"]` before comparing the amount. If not found, FIN-001 fails and the outcome is `manager_review`. If the amount exceeds the limit, FIN-001 fails and the outcome is `manager_review`.

**Test:** `test_no_known_limit_for_the_grade_goes_to_the_manager`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`

### GR3: Consistent Duplicate Detection
Vendors must be compared in a case-insensitive, whitespace-normalized way so "Cafe  Aroma", "CAFE AROMA", and "cafe aroma" all match. Dates must be compared as `datetime.date` objects, not as text, so "2026-12-07" and date(2026, 12, 7) are treated identically. The duplicate check must use a set or dict built once from `earlier_claims`, so each claim is checked in constant time, not linear time (important if an employee has hundreds of claims on file).

**Enforcement:** Use a helper function to normalize vendor names (uppercase and collapse consecutive spaces). Parse all dates with `datetime.date.fromisoformat()`. Build the duplicate set once before checking the new claim.

**Test:** `test_a_duplicate_is_refused_by_fin_008` with different capitalization and spacing, `test_same_vendor_on_another_day_is_not_a_duplicate`

## How Each Requirement Will Be Tested

1. **FIN-001 Meal Limit:** Run `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`. Verify that claims at the limit pass, claims over the limit go to manager review, and unknown grades go to manager review.

2. **FIN-003 Deadline:** Run `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`. Verify that claims exactly 30 days old pass and claims 31 days old are refused with `decided_by="FIN-003"`.

3. **FIN-008 Duplicates:** Run `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`. Verify that a claim with the same vendor and date as an earlier claim is refused with `decided_by="FIN-008"`, and that the same vendor on a different day is not a duplicate.

4. **Decision Priority:** Run `test_a_duplicate_wins_over_the_deadline`. Verify that a claim that is both a duplicate and past the deadline is refused as FIN-008, not FIN-003.

5. **Check Metadata:** Run `test_each_check_says_what_was_compared`. Verify that each check has a truthy `"checked"` field and a boolean `"passed"` field.

6. **Full Integration:** Run `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`. Verify the response is "Approved automatically (AUTO-001)".

7. **Code Quality:** Run `uv run check.py` to verify no linting errors, no type errors, and no security issues.

8. **Regression:** Run `uv run pytest` to verify all earlier module tests still pass.
