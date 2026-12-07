# Execution Plan: Module 5

## Files to Change

### 1. `links.py` (modify)
Fill in the four empty functions that implement signed link security and first-click-wins decision recording:

- `sign(payload, key)` - Compute HMAC-SHA256 signature as 64 lowercase hex characters
- `make_token(claim_id, decision, expires_at, key)` - Build the four-part token with signature
- `check_token(token, key, now)` - Validate token structure, verify signature, check expiry
- `record_decision(conn, claim_id, new_status)` - Atomic UPDATE with WHERE guard for first-click-wins

**Order:** Implement in the order listed above. Each function builds on the previous one conceptually (sign → make_token uses sign → check_token uses sign → record_decision is independent).

## Tests to Write

No new test files. The locked test file `tests/test_module5.py` has 10 tests that completely specify the behavior:

- `test_the_signature_is_hmac_sha256_in_hex()` - signature format and uniqueness
- `test_a_good_link_works()` - valid token accepted
- `test_a_changed_letter_is_refused()` - tampering detection
- `test_a_link_signed_with_another_key_is_refused()` - wrong key rejected
- `test_a_badly_formed_token_is_refused()` - malformed input handling
- `test_an_expired_link_is_refused()` - expiry boundary check
- `test_the_first_click_records_the_decision()` - first UPDATE succeeds
- `test_a_second_click_changes_nothing()` - second UPDATE is no-op
- `test_a_claim_that_is_not_waiting_is_never_changed()` - WHERE guard works

## Verification Steps

After implementation:
1. Run `uv run pytest tests/test_module5.py` - all 10 tests must pass
2. Run `uv run pytest` - all earlier modules' tests still pass
3. Run `uv run approvals.py list` - shows RC-10 with Approve/Reject links (file it first if needed)
4. Run `uv run approvals.py decide "<approve link>"` - prints "Decision recorded: approved"
5. Run the same command again - prints "Decision already recorded"
6. Run `uv run check.py` - all checks pass

## What We Will Not Do

- Change any given files (`approvals.py`, `approval_pages.py`, `tests/test_module5.py`)
- Add logging or debugging output to `links.py`
- Create additional test files (the 10 locked tests are sufficient)
- Modify the token format or add fields
- Change how `approvals.py` manages the secret key or stores expiry times
- Add link revocation or cancellation features
- Create web UI changes or new routes

## Implementation Notes

The four functions are independent Python functions with no shared state. They use only standard library imports (`hmac`, `hashlib`, `sqlite3`, and `re` for validation). The signature comparison uses `hmac.compare_digest()` to prevent timing attacks. The database UPDATE uses a WHERE clause with `status = 'manager_review'` to implement first-click-wins atomically.
