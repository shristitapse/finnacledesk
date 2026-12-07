# Requirements: Module 5 - Signed Links and First Click Wins

## Goal
Enable managers to approve or reject claims through secure, time-limited links. Each link can be used only once: the first click records the decision, and subsequent clicks change nothing, even if they arrive simultaneously.

## Functional Requirements

### FR1: Cryptographic signatures prevent forgery
Every Approve and Reject link carries an HMAC-SHA256 signature computed over the claim ID, decision type, and expiry timestamp using a secret key (32 random bytes stored in `data/approval.key`). The signature is 64 lowercase hexadecimal characters. Changing any character in the token breaks the signature and makes the link invalid.

**Test:** `test_the_signature_is_hmac_sha256_in_hex()` verifies the signature format and that different inputs or keys produce different signatures. `test_a_changed_letter_is_refused()` confirms that altering the claim ID, decision, expiry, or signature itself makes the token invalid.

### FR2: Token structure is strictly validated
A token has exactly four dot-separated parts: `claim_id.decision.expiry.signature`. The claim ID matches the pattern `EXP-\d+`, the decision is either "approve" or "reject", the expiry is 1-12 digits, and the signature is exactly 64 hexadecimal characters. Any deviation returns "invalid".

**Test:** `test_badly_formed_token_is_refused()` checks empty strings, missing parts, wrong decision values, and nonsense input.

### FR3: Expired links are rejected
A link expires at a specific Unix timestamp (seconds since 1970-01-01 UTC). At or after that time (`now >= expires_at`), the link returns "expired" rather than "invalid", so the system can tell the user why the link didn't work.

**Test:** `test_an_expired_link_is_refused()` verifies that tokens at or after their expiry time return "expired", and `test_a_good_link_works()` confirms that tokens before their expiry work correctly.

### FR4: First click wins
The manager's decision is recorded only if the claim's status is still "manager_review". A single UPDATE statement sets the status and decided_by fields WHERE the claim_id matches AND status equals "manager_review". The row count (1 or 0) indicates whether this click was the first. No separate read happens, so two simultaneous clicks cannot both pass a check.

**Test:** `test_the_first_click_records_the_decision()` confirms the first click updates the database. `test_a_second_click_changes_nothing()` verifies that a second click (even with a different decision) leaves the first decision unchanged. `test_a_claim_that_is_not_waiting_is_never_changed()` ensures claims in other statuses are untouched.

## Guardrails

### G1: Timing attacks cannot reveal signature correctness
Signatures are compared using `hmac.compare_digest()`, not `==`. This function takes constant time regardless of how many characters match, preventing an attacker from learning the correct signature one character at a time by measuring response times.

**Enforcement:** The `sign()` and `check_token()` functions use `hmac.compare_digest()` for all signature comparisons, as required by the module rules.

### G2: Race conditions cannot record two decisions
The "first click wins" logic uses a single guarded UPDATE with a WHERE clause that includes `status = 'manager_review'`. SQLite's row-level locking ensures that only one UPDATE can match the row, even if two requests arrive simultaneously. The row count tells the application whether this request won the race.

**Enforcement:** `record_decision()` performs one UPDATE with the status check in the WHERE clause and returns `cursor.rowcount == 1`. It never reads the status separately, which would create a race condition.

### G3: The secret key never leaves the system
The signing key in `data/approval.key` is never logged, printed, or sent over the network. It is read by `approvals.py` and passed to the functions in `links.py`, but those functions only use it for HMAC computation.

**Enforcement:** `links.py` has no print or logging statements. The key is a parameter, not a global variable, so it stays within the call stack. `data/approval.key` is already in `.gitignore`, preventing accidental commits.

### G4: Transaction management belongs to the caller
`record_decision()` does not call `conn.commit()`. The calling code in `approvals.py` wraps it in a BEGIN IMMEDIATE...COMMIT/ROLLBACK block, allowing the transaction to include other operations (like updating the approval_requests table) atomically.

**Enforcement:** `record_decision()` modifies the database but does not commit. If an exception occurs, `approvals.py` rolls back the transaction, as shown in its `decide()` function.

## Out of Scope
- Link generation and storage (handled by `approvals.py`)
- Web pages and routing (handled by `approval_pages.py`)
- Employee notification or audit logging beyond the existing database fields
- Revocation or cancellation of links after they are issued
