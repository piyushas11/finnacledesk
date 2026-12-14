# Module 5 Requirements: Signed Links and "First Click Wins"

## Goal
Implement four functions in `links.py` that create and validate cryptographically signed approval links, and record manager decisions exactly once even when multiple requests arrive simultaneously.

## Functional Requirements

### FR1: Create HMAC-SHA256 signatures
`sign(payload, key)` creates a signature by computing HMAC-SHA256 of the payload (UTF-8 encoded) using the given key, returning exactly 64 lowercase hexadecimal characters (0-9, a-f).

**Test:** Call `sign("EXP-0035.approve.1800172800", KEY)` and verify it returns `"c4cc7040613084bd8ff103de8d4a19e38484fc1427fd9ca78c7308e21764bf9c"`.

### FR2: Build signed tokens
`make_token(claim_id, decision, expires_at, key)` assembles a token in the format `claim_id.decision.expires_at.signature` where the signature covers the first three parts joined by dots.

**Test:** Call `make_token("EXP-0035", "approve", LATER, KEY)` and verify the result starts with `"EXP-0035.approve."`, has exactly 3 dots, and passes validation in `check_token`.

### FR3: Validate token form and signature
`check_token(token, key, now)` validates that a token has the correct form (claim_id matches `EXP-\d+`, decision is `approve` or `reject`, expiry is 1-12 digits, signature is exactly 64 hex characters) and that the signature matches. Invalid tokens return `("invalid", "", "")`.

**Test:** Change any single character in a valid token (in the claim_id, decision, expiry, or signature) and verify `check_token` returns `("invalid", "", "")`.

### FR4: Reject expired tokens
`check_token` returns `("expired", claim_id, decision)` when the current time (`now`) is at or after the token's expiry timestamp, even though the signature is valid.

**Test:** Create a token with expiry at time `NOW`, call `check_token` with `now=NOW`, and verify the outcome is `"expired"` with the parsed claim_id and decision still returned.

### FR5: Record decisions exactly once
`record_decision(conn, claim_id, new_status)` updates a claim's status to `new_status` and sets `decided_by` to `"manager"` only if the claim's current status is `"manager_review"`. It returns `True` if this was the first click (one row updated) or `False` if the claim was already decided (zero rows updated).

**Test:** Call `record_decision` twice with different statuses and verify the first call returns `True` and changes the status, while the second call returns `False` and changes nothing.

## Guardrails

### G1: Timing-safe signature comparison
The signature comparison in `check_token` uses `hmac.compare_digest`, never `==` or `!=`. This prevents timing attacks where an attacker could measure how long the comparison takes to deduce which characters of a forged signature were correct.

**Enforcement:** The code uses `hmac.compare_digest(computed_sig, provided_sig)` to compare the computed signature with the one in the token. Normal equality (`==`) is acceptable for claim_id and decision since they are not secret.

**Test:** Code review confirms `hmac.compare_digest` is used for signature comparison.

### G2: Atomic "first click wins" logic
The decision recording is a single guarded UPDATE statement with a WHERE clause that includes `status = 'manager_review'`. This prevents race conditions: if two clicks arrive simultaneously, SQLite's row-level locking ensures only one UPDATE can match the condition and modify the row. No separate SELECT-then-UPDATE is used.

**Enforcement:** The SQL is `UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = 'manager_review'`. The row count (`cursor.rowcount`) tells us whether the UPDATE matched and changed a row.

**Test:** Call `record_decision` twice in the same test and verify the second call returns `False` even though no commit happened between them.

### G3: No transaction management in record_decision
`record_decision` does not call `BEGIN`, `COMMIT`, or `ROLLBACK` because `approvals.py` manages the transaction. The function operates on the connection it receives, which is already inside a transaction controlled by the caller.

**Enforcement:** The function body contains no transaction control statements. It executes one UPDATE and returns the result based on `cursor.rowcount`.

**Test:** Read the function code and verify it contains no calls to `conn.commit()` or `conn.execute("BEGIN")`.

### G4: Secret key never exposed
The signing key is passed as a parameter and used only within the cryptographic operations. It is never printed, logged, returned in error messages, or committed to version control.

**Enforcement:** `links.py` receives the key as `bytes` and passes it directly to `hmac.new()`. The key is not converted to a string, printed, or included in any return value.

**Test:** Run `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` on staged files before commit and verify no matches are found (the key pattern differs, but this checks the broader "no secrets" rule).

## Summary
This module implements cryptographic link signing with HMAC-SHA256 to prevent forgery, validates tokens including form and expiry checks, and records manager decisions with atomic database operations that guarantee only the first click takes effect. All timing-sensitive comparisons use constant-time functions, and the secret key never leaves the cryptographic layer.
