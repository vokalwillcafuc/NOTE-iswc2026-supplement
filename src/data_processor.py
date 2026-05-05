import re
from typing import Dict, Optional


def extract_q_and_text(notam_fields: Dict[str, str]) -> Optional[str]:
    q_field = notam_fields.get("Q", "")
    if not q_field:
        return None

    q_code_match = re.search(r"Q([A-Z]{4})", q_field)
    if not q_code_match:
        return None

    e_text = notam_fields.get("E", "").strip() or "No description provided"
    q_code = q_code_match.group(1)
    return f"Q-code: {q_code}. Text: {e_text}"
