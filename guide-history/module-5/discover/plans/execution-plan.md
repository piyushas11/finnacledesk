# Module 5 Execution Plan

## Files to Change

### 1. `links.py` (modify)
Fill in the four empty functions:
- `sign()`: Compute HMAC-SHA256 and return as 64 lowercase hex characters
- `make_token()`: Join claim_id, decision, and expires_at with dots, compute signature, append it
- `check_token()`: Strip whitespace, validate form with regex, verify signature with timing-safe comparison, check expiry
- `record_decision()`: Execute one guarded UPDATE statement, return whether a row was changed

## Tests to Run

### Module 5 tests
Run `uv run pytest tests/test_module5.py` to verify all 8 tests pass:
- Signature generation with HMAC-SHA256
- Token creation and validation
- Rejection of altered tokens
- Rejection of tokens signed with wrong key
- Rejection of malformed tokens
- Expiry checking
- First click records decision
- Second click changes nothing
- Claims not in manager_review are never changed

### All tests
Run `uv run pytest` to ensure earlier modules still work.

### Integration tests
Run `uv run approvals.py list` to see a waiting claim with links, then `uv run approvals.py decide "<link>"` to record a decision and verify the second attempt reports "already recorded".

### Code quality
Run `uv run check.py` to verify all code quality checks pass.

## What We Will Not Do

- Change any file other than `links.py` (the given files `approvals.py`, `approval_pages.py`, `tests/test_module5.py` remain unchanged)
- Modify the locked test file `tests/test_module5.py`
- Add logging or printing of the secret key
- Add transaction management (BEGIN/COMMIT) in `record_decision` since the caller manages transactions
- Add extra features beyond the four required functions

## Implementation Notes

The work is straightforward: each function has a clear contract in its docstring. The key technical points are:
- Use `hmac.new(key, payload.encode("utf-8"), hashlib.sha256).hexdigest()` for signing
- Use regex `^(EXP-\d+)\.(approve|reject)\.(\d{1,12})\.([0-9a-f]{64})$` for token validation
- Use `hmac.compare_digest()` for signature comparison to prevent timing attacks
- Use `cursor.rowcount` after UPDATE to determine if the first click succeeded
