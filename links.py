"""Module 5: signed Approve and Reject links, and "first click wins". Plain Python, no web code.

approvals.py (given) holds the secret key, stores each link's expiry and shows the pages;
it calls these four functions.

A token looks like:  EXP-0035.approve.1795755245.<signature>
  claim ID . decision (approve or reject) . expiry (seconds since 1970, UTC) . signature
The signature is HMAC-SHA256, written as 64 hexadecimal characters, made with the secret key
over the first three parts joined by dots ("EXP-0035.approve.1795755245").
"""

import hashlib
import hmac
import re
import sqlite3


def sign(payload: str, key: bytes) -> str:
    """The HMAC-SHA256 of payload (as UTF-8) with key, as 64 lower-case hexadecimal characters."""
    payload_bytes = payload.encode("utf-8")
    signature = hmac.new(key, payload_bytes, hashlib.sha256)
    return signature.hexdigest()


def make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str:
    """claim_id.decision.expires_at.signature, where the signature is sign() of the first three parts."""
    payload = f"{claim_id}.{decision}.{expires_at}"
    signature = sign(payload, key)
    return f"{payload}.{signature}"


def check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]:
    """Check a token. Return (outcome, claim_id, decision).

    outcome is "invalid" (wrong form: claim IDs look like EXP-0035, the decision is approve or
    reject, the expiry is digits, the signature is 64 hex characters; or a signature that doesn't
    match), "expired" (now is at or after the expiry), or "ok". For "invalid", return "" for
    claim_id and decision. Compare signatures with hmac.compare_digest, never with ==, so the
    time taken doesn't reveal how many characters matched.
    """
    # Strip whitespace from token
    token = token.strip()
    
    # Validate token form with regex
    pattern = re.compile(r'^(EXP-\d+)\.(approve|reject)\.(\d{1,12})\.([0-9a-f]{64})$')
    match = pattern.match(token)
    
    if not match:
        return ("invalid", "", "")
    
    # Extract parts
    claim_id = match.group(1)
    decision = match.group(2)
    expiry_str = match.group(3)
    provided_sig = match.group(4)
    
    # Parse expiry as integer
    expiry = int(expiry_str)
    
    # Reconstruct payload and compute expected signature
    payload = f"{claim_id}.{decision}.{expiry}"
    expected_sig = sign(payload, key)
    
    # Compare signatures using timing-safe comparison
    if not hmac.compare_digest(expected_sig, provided_sig):
        return ("invalid", "", "")
    
    # Check expiry (at or after expiry timestamp means expired)
    if now >= expiry:
        return ("expired", claim_id, decision)
    
    return ("ok", claim_id, decision)


def record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool:
    """Record the manager's decision only if the claim is still waiting. Return True if this click was first.

    Use one guarded UPDATE: set status to new_status and decided_by to 'manager' WHERE the claim_id
    matches AND status is still 'manager_review'. The row count says whether it changed a row:
    1 means this click was first; 0 means someone already decided, and nothing changes.
    Don't commit: approvals.py runs this inside its own transaction.
    """
    cursor = conn.execute(
        "UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = 'manager_review'",
        (new_status, "manager", claim_id)
    )
    return cursor.rowcount == 1
