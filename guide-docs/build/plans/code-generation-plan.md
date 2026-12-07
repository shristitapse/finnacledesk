# Code Generation Plan: Module 5

## Implementation Steps

### Step 1: Add imports
- [x] Add `import hmac` to links.py
- [x] Add `import hashlib` to links.py  
- [x] Add `import re` to links.py for token validation patterns

**Why:** These are the only standard library modules needed. `hmac` and `hashlib` for HMAC-SHA256 signatures, `re` for validating claim ID and signature formats. `sqlite3` is already imported.

---

### Step 2: Implement sign()
- [x] Create HMAC object using `hmac.new(key, payload.encode('utf-8'), hashlib.sha256)`
- [x] Return `hmac_obj.hexdigest()` for lowercase hex output

**Why:** The docstring specifies "HMAC-SHA256 of payload (as UTF-8) with key, as 64 lower-case hexadecimal characters". The test expects lowercase hex, and `hexdigest()` provides exactly that format.

---

### Step 3: Implement make_token()
- [x] Build the payload string: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return `f"{payload}.{signature}"`

**Why:** The token format is "claim_id.decision.expires_at.signature" where the signature covers only the first three parts. Building the payload first keeps the code clear and matches the test expectations.

---

### Step 4: Implement check_token() - structure validation
- [x] Handle empty/whitespace tokens: return `("invalid", "", "")`
- [x] Split token on `.` and verify exactly 4 parts
- [x] Extract claim_id, decision, expiry_str, provided_sig from parts
- [x] Validate claim_id matches pattern `^EXP-\d+$` using re.match
- [x] Validate decision is either "approve" or "reject"
- [x] Validate expiry_str is 1-12 digits using pattern `^\d{1,12}$`
- [x] Validate provided_sig is exactly 64 hex chars using pattern `^[0-9a-f]{64}$`
- [x] If any validation fails, return `("invalid", "", "")`

**Why:** We validate structure before computing signatures to avoid wasting time on obviously malformed tokens. The patterns match the test expectations (EXP-0035, approve/reject, integer timestamps, 64-char hex).

---

### Step 5: Implement check_token() - signature verification
- [x] Parse expiry_str to int: `expires_at = int(expiry_str)`
- [x] Build the expected payload: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Compute expected signature: `expected_sig = sign(payload, key)`
- [x] Compare using `hmac.compare_digest(expected_sig, provided_sig)`
- [x] If signatures don't match, return `("invalid", "", "")`

**Why:** We use `hmac.compare_digest()` instead of `==` to prevent timing attacks. Even though both strings are hex, constant-time comparison prevents learning the correct signature one byte at a time.

---

### Step 6: Implement check_token() - expiry check
- [x] Check if `now >= expires_at`
- [x] If expired, return `("expired", claim_id, decision)`
- [x] Otherwise return `("ok", claim_id, decision)`

**Why:** The docstring says "at or after" means expired, so `>=` is correct. We return claim_id and decision even for expired tokens (but empty strings for invalid ones) so the caller can show useful error messages.

---

### Step 7: Implement record_decision()
- [x] Execute UPDATE with WHERE guard: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Pass parameters: `(new_status, claim_id)`
- [x] Get the cursor from the execute result
- [x] Return `cursor.rowcount == 1`

**Why:** The WHERE clause with `status = 'manager_review'` ensures only waiting claims are updated. The row count is 1 if this was the first click (one row matched and changed), or 0 if already decided or not waiting (no rows matched). No separate read means no race condition.

---

### Step 8: Verify with tests
- [x] Run `uv run pytest tests/test_module5.py` and confirm all 10 tests pass
- [x] Run `uv run pytest` and confirm all tests from earlier modules still pass

**Why:** The locked tests completely specify the expected behavior. All must pass before manual testing.

---

### Step 9: Manual testing with approvals.py
- [x] Run `uv run approvals.py list` to see waiting claims with links
- [x] If no claims waiting, file RC-10: `uv run ask.py --receipt receipts/RC-10.png --as E013`, then `uv run ask.py "Yes, file it" --as E013`
- [x] Copy an Approve link from the output
- [x] Run `uv run approvals.py decide "<link>"` and verify "Decision recorded: approved"
- [x] Run the same command again and verify "Decision already recorded"

**Why:** This tests the functions through the actual application flow, confirming that the signature and first-click-wins logic work end-to-end.

---

### Step 10: Run final checks
- [x] Run `uv run check.py` and confirm all checks pass

**Why:** The check.py script verifies code quality, style, and project-specific requirements. All checks must pass before the module is complete.

---

## Implementation Order

The steps are ordered to build incrementally:
1. Imports (prerequisites)
2. `sign()` (foundation for other functions)
3. `make_token()` (uses `sign()`)
4. `check_token()` structure validation (can test partially)
5. `check_token()` signature verification (uses `sign()`)
6. `check_token()` expiry check (completes the function)
7. `record_decision()` (independent of other functions)
8-10. Testing and verification

Each step can be tested incrementally, and the tests will pass as we complete each function.
