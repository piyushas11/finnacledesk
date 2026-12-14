# Requirement Verification Questions for Module 5

## Question 1: Signature comparison timing safety
The instructions say to use `hmac.compare_digest` to compare signatures, which prevents timing attacks where an attacker could measure how long the comparison takes to figure out which characters were right. Should we also use this same approach if we need to compare any other sensitive values (like the claim_id or decision) during token checking?

A. Use `hmac.compare_digest` for all comparisons in check_token  
B. Use `hmac.compare_digest` only for the signature; normal `==` is fine for claim_id and decision  
C. Use `hmac.compare_digest` for signature and claim_id, but `==` for decision  
D. Other (please describe)

**Recommended: B** — The signature already protects the entire token. If the signature matches, we know the whole token is authentic and hasn't been tampered with. The claim_id and decision are not secrets, so their comparison timing doesn't matter.

[Answer]: B 

## Question 2: Token validation order
When checking a token, we need to verify its form (correct pattern), its signature (authentic), and its expiry (not expired). What order should these checks happen in?

A. Form → Signature → Expiry  
B. Form → Expiry → Signature  
C. Signature → Form → Expiry  
D. Other (please describe)

**Recommended: A** — Check the cheapest thing first (form), then the cryptographic check (signature), then the time check (expiry). If the form is wrong, we save time by not attempting to verify an invalid signature.

[Answer]: A

## Question 3: What happens with invalid expiry timestamps?
If a token has the right form but the expiry part contains invalid digits (like "999999999999" which would be year 33658), should we treat this as "invalid" or try to compare it with `now` and potentially get "expired"?

A. Treat any expiry timestamp that can be parsed as an integer as valid for form checking, then check if it's expired  
B. Validate that the expiry is a reasonable timestamp (like within 100 years of now) during form checking  
C. Just check it's digits; let the expiry comparison handle any weird values  
D. Other (please describe)

**Recommended: C** — The docstring says the expiry should be "digits" for form checking. As long as it's digits and can become an integer, we can compare it with `now`. An absurdly far-future date would just be "not expired yet."

[Answer]: C

## Question 4: Transaction isolation for record_decision
The `record_decision` function doesn't commit because `approvals.py` manages the transaction. The instruction says this prevents two clicks at the same moment from both passing the read. Should we add any additional locking hints or rely on SQLite's default transaction isolation?

A. Rely on SQLite's default isolation; the guarded UPDATE with WHERE clause is enough  
B. Add `BEGIN IMMEDIATE` before the UPDATE to lock earlier  
C. Add row-level locking with SELECT ... FOR UPDATE  
D. Other (please describe)

**Recommended: A** — The caller (`approvals.py`) already uses `BEGIN IMMEDIATE`, which locks the database before our function runs. Our guarded UPDATE with the WHERE clause checking `status = 'manager_review'` is atomic, so only one click can change the row from that status.

[Answer]: A

## Question 5: Handling empty or whitespace-only tokens
The `check_token` function receives a token string. Should we strip whitespace from it before processing, or treat any whitespace as making it invalid?

A. Strip leading and trailing whitespace, then validate  
B. Treat any whitespace as invalid  
C. Strip all whitespace everywhere  
D. Other (please describe)

**Recommended: A** — Users might accidentally copy a link with trailing whitespace. Stripping leading/trailing whitespace (like `token.strip()`) is forgiving and matches what `approvals.py` does with `token_from_link`, which calls `.strip()`.

[Answer]: A

## Question 6: Return values when a token is invalid
When `check_token` finds an invalid token (wrong form, bad signature, etc.), the docstring says to return `("invalid", "", "")` with empty strings for claim_id and decision. Should we do the same for expired tokens, or return the parsed claim_id and decision even though the token is expired?

A. For expired tokens, return the parsed claim_id and decision: `("expired", claim_id, decision)`  
B. For expired tokens, return empty strings like invalid: `("expired", "", "")`  
C. Return the claim_id but empty decision for expired  
D. Other (please describe)

**Recommended: A** — The test file shows `check_token(token, KEY, NOW) == ("expired", "EXP-0035", "reject")`, which means expired tokens should return the parsed claim_id and decision. This makes sense: the token's signature is valid, we just won't act on it because it's too old.

[Answer]: A

---

## Assumptions

1. **The token pattern is fixed**: The token must match `EXP-\d+` for the claim_id, `approve` or `reject` for the decision, 1-12 digits for the expiry, and exactly 64 hex characters for the signature.

2. **The signature is lowercase hex**: The `sign()` function should return lowercase hexadecimal characters (0-9, a-f), matching the test which checks that all characters are in "0123456789abcdef".

3. **The key is bytes, the payload is string**: The `sign()` function receives a string payload which must be encoded to UTF-8 bytes for HMAC, and a bytes key which is used as-is.

4. **record_decision only sets two fields**: When recording a decision, we UPDATE both `status` (to the new_status parameter) and `decided_by` (to the fixed value "manager"), but nothing else.

5. **The connection is already in a transaction**: We don't need to call BEGIN or COMMIT in `record_decision` because the caller manages transactions.

6. **A token at exactly the expiry timestamp is expired**: The test shows `check_token(make_token("EXP-0035", "reject", NOW, KEY), KEY, NOW)[0] == "expired"`, which means `now >= expiry` is expired, not `now > expiry`.
