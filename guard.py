"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Staff ID pattern: E (uppercase or lowercase) followed by 3-4 digits, as a whole word
    pattern = r"\b[Ee]\d{3,4}\b"
    
    # Find all staff IDs in the message
    found_ids = re.findall(pattern, text)
    
    # Check each found ID against the asker's ID (case-insensitive)
    asker_id_upper = asker_id.upper()
    for found_id in found_ids:
        if found_id.upper() != asker_id_upper:
            # Found another employee's ID
            return {
                "title": "Can't access other employees' information",
                "reason": "I can only show your own expense claims and policies"
            }
    
    # No other employee IDs found, or only the asker's own ID
    return None

