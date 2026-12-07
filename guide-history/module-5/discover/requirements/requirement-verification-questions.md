# Requirements Verification Questions: Module 5

## Questions

### Q1: Token component validation
When checking a token in `check_token()`, which validation approach should we use for the claim ID format?

A. Use a regex pattern like `EXP-\d+` to strictly validate the format  
B. Accept any non-empty string as a claim ID  
C. Check that it starts with "EXP-" but don't validate the number part  
D. Other (please describe)

**Recommended: A** - The tests show claim IDs follow the EXP-0035 pattern, and strict validation prevents malformed tokens from reaching the database layer.

[Answer]: A. Use a regex pattern like `EXP-\d+` to strictly validate the format

---

### Q2: Token expiry boundary
The docstring says "expired" means "now is at or after the expiry". Should we treat the exact expiry second as expired?

A. Yes, treat `now >= expires_at` as expired (at or after)  
B. No, treat only `now > expires_at` as expired (strictly after)  
C. Use `now >= expires_at` to match the docstring exactly  
D. Other (please describe)

**Recommended: C (same as A)** - The docstring explicitly says "at or after", so `now >= expires_at` is correct.

[Answer]: C. Use `now >= expires_at` to match the docstring exactly

---

### Q3: Decision validation in token
Should `check_token()` validate that the decision is either "approve" or "reject"?

A. Yes, reject tokens with any other decision value as "invalid"  
B. No, accept any decision string and let approvals.py handle it  
C. Accept approve/reject but also allow approved/rejected  
D. Other (please describe)

**Recommended: A** - The docstring says "the decision is approve or reject", and the tests show only these two values, so we should enforce it.

[Answer]: . Yes, reject tokens with any other decision value as "invalid" 

---

### Q4: Signature length validation
Should we validate that the signature part is exactly 64 hexadecimal characters before comparing?

A. Yes, check length and hex pattern first, then compare with compare_digest  
B. No, just use compare_digest and let it handle any length  
C. Check length only, not the hex pattern  
D. Other (please describe)

**Recommended: A** - The docstring specifies "64 hex characters", and pre-validation prevents wasting time on obviously wrong signatures while keeping the timing-safe comparison for valid-looking ones.

[Answer]: A. Yes, check length and hex pattern first, then compare with compare_digest  

---

### Q5: Database error handling in record_decision
If the UPDATE in `record_decision()` fails with a database error (not just zero rows), should we let the exception propagate?

A. Yes, let it propagate so approvals.py can roll back the transaction  
B. No, catch it and return False  
C. Catch it and return True  
D. Other (please describe)

**Recommended: A** - The function doesn't commit, and approvals.py manages the transaction with try/except, so propagating exceptions is correct.

[Answer]: A. Yes, let it propagate so approvals.py can roll back the transaction 

---

### Q6: Empty or whitespace tokens
Should `check_token()` handle empty strings or whitespace-only strings?

A. Return ("invalid", "", "") for empty/whitespace tokens  
B. Let the parsing fail naturally and catch the exception  
C. Strip whitespace first, then validate  
D. Other (please describe)

**Recommended: A** - The tests include an empty string case expecting ("invalid", "", ""), and explicit handling is clearer than relying on exception catching.

[Answer]: A. Return ("invalid", "", "") for empty/whitespace tokens 

---

## Assumptions

1. **HMAC-SHA256 encoding**: We'll encode the payload as UTF-8 before computing the HMAC, as specified in the `sign()` docstring.

2. **Hexadecimal case**: The signature will be lowercase hex, as shown in the test (`c4cc7040...` not `C4CC7040...`).

3. **Token component separator**: The token uses a dot (`.`) to separate the four parts, and we'll use `token.split(".")` to parse it.

4. **Database row count**: SQLite's `cursor.rowcount` after an UPDATE tells us how many rows changed; 1 means first click, 0 means already decided.

5. **Timing-safe comparison**: We'll use `hmac.compare_digest()` even though the computed and provided signatures are both hex strings, to prevent timing attacks.

6. **No logging of sensitive data**: We won't log the secret key, signatures, or tokens in any form.
