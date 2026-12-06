# Module 4: Requirements Verification Questions

## Question 1: Duplicate check - which date format arrives in earlier_claims?

The docstring says `expense_date` is "YYYY-MM-DD" format. When comparing duplicates, should I:

**A) Convert the string to `datetime.date` for both the new claim and earlier claims** *(recommended)*
**B) Compare the date strings directly as text**
**C) Parse only the new claim's date, leave earlier claims as strings**
**D) Other (please describe)**

**Why A:** The rules say "Compare dates as dates (datetime.date), never as text", and this applies everywhere, including the duplicate check. This keeps the comparison type-safe.

[Answer]: A) Convert the string to `datetime.date` for both the new claim and earlier claims

---

## Question 2: Vendor normalization - what exactly counts as "extra spaces"?

For duplicate detection, vendors match "ignoring capitals and extra spaces". Should normalization:

**A) Trim leading/trailing spaces and collapse multiple consecutive spaces to one** *(recommended)*
**B) Remove all spaces entirely**
**C) Only remove leading and trailing spaces, keep internal spacing as-is**
**D) Other (please describe)**

**Why A:** "Cafe  Aroma" matching "CAFE AROMA" (from the docstring example) suggests collapsing multiple consecutive spaces into one, plus converting to uppercase for comparison. This handles typos without being too aggressive.

[Answer]: A) Trim leading/trailing spaces and collapse multiple consecutive spaces to one

---

## Question 3: Check order - which rule runs first if multiple fail?

The docstring says "in this order" for the three rules. When multiple rules fail, which logic should apply:

**A) Check all three rules, then report the first failure in rule order (FIN-001, FIN-003, FIN-008)** *(recommended)*
**B) Stop checking as soon as one rule fails, report only that failure**
**C) Check all three, report all failures**
**D) Other (please describe)**

**Why A:** Test `test_a_duplicate_wins_over_the_deadline` shows a duplicate that is also late must be refused as FIN-008, not FIN-003. This means we need to check all rules first, then decide what to report based on priority: duplicates beat deadline failures.

[Answer]: A) Check all three rules, then report the first failure in rule order (FIN-001, FIN-003, FIN-008)

---

## Question 4: Manager review - what check results when a claim goes to manager_review?

When a claim goes to `manager_review` (e.g., over the limit or unknown grade), what should the checks array show:

**A) Show all three checks with their actual pass/fail status**
**B) Stop checking after the first failure and show only that**
**C) Mark all checks as failed**
**D) Other (please describe)**

**Why A:** Test `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` checks that `result["checks"][0]["passed"]` is False when over the limit. This implies we still run all checks and report their true status, even when the outcome is manager_review.

[Answer]: A) Show all three checks with their actual pass/fail status

---

## Question 5: Empty grade - which outcome when the grade is "" or not in the rule card?

When `grade` is an empty string or not in the meal_limit dictionary:

**A) manager_review with decided_by="" and FIN-001 check marked as failed** *(recommended)*
**B) refused with decided_by="FIN-001"**
**C) manager_review but mark FIN-001 as passed (assume unlimited)**
**D) Other (please describe)**

**Why A:** Test `test_no_known_limit_for_the_grade_goes_to_the_manager` confirms manager_review is the outcome. The rule is "anything not clearly fine goes to manager_review, never to approval", and an unknown grade is not clearly fine.

[Answer]: A) manager_review with decided_by="" and FIN-001 check marked as failed

---

## Question 6: Check "checked" field format - how much detail?

Each check needs a `"checked"` field showing what was compared. How verbose should this be:

**A) Short, factual statement like "2600 against limit 2500 for grade 3"** *(recommended)*
**B) Very detailed like "Claim amount of ₹2,600.00 compared against meal limit of ₹2,500.00 for employee grade 3"**
**C) Minimal like "2600 vs 2500"**
**D) Other (please describe)**

**Why A:** Test `test_each_check_says_what_was_compared` only requires that `check["checked"]` exists and is truthy. Keep it readable but concise: include the values and what they mean, without excessive formatting.

[Answer]: A) Short, factual statement like "2600 against limit 2500 for grade 3"

---

## Assumptions

1. **Date parsing:** The `expense_date` field in both `claim` and `earlier_claims` arrives as a string in "YYYY-MM-DD" format. I'll parse it once per claim using `datetime.date.fromisoformat()`.

2. **Vendor field presence:** The `vendor` field is always present in both `claim` and each item in `earlier_claims`, never None or missing.

3. **Amount is numeric:** The `amount` field in `claim` is already a number (int or float), not a string.

4. **Rules structure:** The `rules` dict always has the keys `"meal_limit"` (a dict) and `"max_age_days"` (an int).

5. **Decision priority:** When multiple rules fail, the return value follows this priority: FIN-008 (duplicate) > FIN-003 (deadline) > manager_review for other failures. Only when all three pass do we return approved with AUTO-001.

6. **Check names:** I'll use clear, short names for each check following the pattern in the tests: "Meal limit", "Claim age", "Duplicate check".
