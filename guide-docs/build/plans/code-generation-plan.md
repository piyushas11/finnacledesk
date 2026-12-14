# Module 5 Code Generation Plan

## Implementation Steps

### Step 1: Implement `sign()` function
- [x] Import `hmac` and `hashlib` modules at the top of `links.py`
- [x] Encode the payload string to UTF-8 bytes
- [x] Create HMAC-SHA256 hash using `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return the hexadecimal digest (automatically lowercase)

### Step 2: Implement `make_token()` function
- [x] Join claim_id, decision, and expires_at with dots to form the payload: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return the payload with signature appended: `f"{payload}.{signature}"`

### Step 3: Implement `check_token()` function
- [x] Strip leading and trailing whitespace from the token
- [x] Use regex to validate the token form and extract parts: `^(EXP-\d+)\.(approve|reject)\.(\d{1,12})\.([0-9a-f]{64})$`
- [x] If regex doesn't match, return `("invalid", "", "")`
- [x] Parse the expiry as an integer
- [x] Reconstruct the payload from the first three parts
- [x] Compute the expected signature by calling `sign(payload, key)`
- [x] Compare signatures using `hmac.compare_digest(expected_sig, provided_sig)`
- [x] If signatures don't match, return `("invalid", "", "")`
- [x] Check if `now >= expiry` (at or after expiry means expired)
- [x] If expired, return `("expired", claim_id, decision)`
- [x] Otherwise return `("ok", claim_id, decision)`

### Step 4: Implement `record_decision()` function
- [x] Execute UPDATE statement: `UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = 'manager_review'`
- [x] Use parameters: `(new_status, "manager", claim_id)`
- [x] Get the cursor from the execute result
- [x] Check `cursor.rowcount` to see if exactly 1 row was updated
- [x] Return `True` if rowcount is 1 (first click), `False` otherwise (already decided or not waiting)

### Step 5: Run tests and verify
- [x] Run `uv run pytest tests/test_module5.py` and verify all tests pass
- [x] Run `uv run pytest` to verify all earlier tests still pass
- [x] Run `uv run check.py` to verify code quality

### Step 6: Integration testing
- [x] Run `uv run approvals.py list` to see waiting claims with links
- [x] Run `uv run approvals.py decide "<approve_link>"` to test decision recording
- [x] Run the same decide command again to verify "Decision already recorded" message

## Technical Details

**Imports needed:**
```python
import hmac
import hashlib
import re
```

**Regex pattern for token validation:**
```python
TOKEN_PATTERN = re.compile(r'^(EXP-\d+)\.(approve|reject)\.(\d{1,12})\.([0-9a-f]{64})$')
```

**Key implementation constraints:**
- Use `hmac.compare_digest()` for signature comparison (constant-time, prevents timing attacks)
- Do not use `==` or `!=` for signature comparison
- Do not call `conn.commit()` in `record_decision()`
- Use `cursor.rowcount` to check if the UPDATE affected a row
- Strip whitespace from tokens before processing
- Return parsed claim_id and decision for expired tokens (not empty strings)
