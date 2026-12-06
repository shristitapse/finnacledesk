"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re

# Pattern: letter E followed by 3 or more digits, as a whole word (case-insensitive)
STAFF_ID_PATTERN = re.compile(r'\bE\d{3,}\b', re.IGNORECASE)


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Find all staff IDs in the message
    found_ids = STAFF_ID_PATTERN.findall(text)
    if not found_ids:
        return None
    
    # Normalize to uppercase and deduplicate
    found_ids_upper = set(id.upper() for id in found_ids)
    asker_id_upper = asker_id.upper()
    
    # Check if any found ID is not the asker's own
    for found_id in found_ids_upper:
        if found_id != asker_id_upper:
            return {
                "title": "Access denied",
                "reason": "You can only view your own expense claims."
            }
    
    return None
