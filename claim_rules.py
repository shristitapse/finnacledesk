"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def _normalize_vendor(vendor: str) -> str:
    """Normalize vendor name: uppercase and collapse consecutive spaces to one."""
    return " ".join(vendor.split()).upper()


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Step 2: Parse the claim's expense date
    claim_date = date.fromisoformat(claim["expense_date"])
    
    # Step 3: Build the duplicate detection set
    earlier_pairs = set()
    for item in earlier_claims:
        item_date = date.fromisoformat(item["expense_date"])
        normalized_vendor = _normalize_vendor(item["vendor"])
        earlier_pairs.add((normalized_vendor, item_date))
    
    # Step 4: Implement FIN-001 Meal Limit check
    checks = []
    grade = claim["grade"]
    limit = rules["meal_limit"].get(grade)
    
    if limit is None:
        fin001_passed = False
        checked_msg = f"no limit found for grade '{grade}'"
    else:
        fin001_passed = claim["amount"] <= limit
        checked_msg = f"{claim['amount']} against limit {limit} for grade {grade}"
    
    checks.append({
        "rule_id": "FIN-001",
        "name": "Meal limit",
        "checked": checked_msg,
        "passed": fin001_passed
    })
    
    # Step 5: Implement FIN-003 Deadline check
    age_days = (today - claim_date).days
    max_age_days = rules["max_age_days"]
    fin003_passed = age_days <= max_age_days
    
    checks.append({
        "rule_id": "FIN-003",
        "name": "Claim age",
        "checked": f"{age_days} days old, limit {max_age_days} days",
        "passed": fin003_passed
    })
    
    # Step 6: Implement FIN-008 Duplicate check
    normalized_claim_vendor = _normalize_vendor(claim["vendor"])
    claim_pair = (normalized_claim_vendor, claim_date)
    is_duplicate = claim_pair in earlier_pairs
    fin008_passed = not is_duplicate
    
    if is_duplicate:
        duplicate_msg = f"{claim['vendor']} on {claim['expense_date']}: duplicate found"
    else:
        duplicate_msg = f"{claim['vendor']} on {claim['expense_date']}: not a duplicate"
    
    checks.append({
        "rule_id": "FIN-008",
        "name": "Duplicate check",
        "checked": duplicate_msg,
        "passed": fin008_passed
    })
    
    # Step 7: Implement decision logic based on check results
    if not fin008_passed:
        # Duplicate takes priority
        return {"decision": "refused", "decided_by": "FIN-008", "checks": checks}
    elif not fin003_passed:
        # Deadline failure
        return {"decision": "refused", "decided_by": "FIN-003", "checks": checks}
    elif not fin001_passed:
        # Over limit or unknown grade goes to manager review
        return {"decision": "manager_review", "decided_by": "", "checks": checks}
    else:
        # All three passed
        return {"decision": "approved", "decided_by": "AUTO-001", "checks": checks}
