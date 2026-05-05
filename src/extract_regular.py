import re
from typing import Dict, Optional


def extract_notam_fields(notam: str) -> Dict[str, Optional[str]]:
    fields = {key: "" for key in ["Q", "A", "B", "C", "D", "E", "F", "G"]}

    id_match = re.search(r"\(([A-Z]\d{4}/\d{2})", notam)
    notam_id = id_match.group(1) if id_match else ""

    operation = "UNKNOWN"
    if "NOTAMN" in notam:
        operation = "NEW"
    elif "NOTAMR" in notam:
        operation = "REPLACE"
    elif "NOTAMC" in notam:
        operation = "CANCEL"

    target = None
    if operation in {"REPLACE", "CANCEL"}:
        target_match = re.search(r"(?:NOTAMR|NOTAMC)\s+([A-Z]\d{4}/\d{2})", notam)
        if target_match:
            target = target_match.group(1)

    pattern = r"{key}\)\s*(.*?)\s*(?=[A-G]\)|$)"
    for key in fields:
        regex = re.compile(pattern.format(key=key), re.DOTALL)
        match = regex.search(notam)
        if not match:
            continue

        value = match.group(1).strip()
        if key in {"E", "G"} and value.endswith(")"):
            value = value[:-1].strip()
        fields[key] = value

    return {
        "id": notam_id,
        "operation": operation,
        "target": target,
        **fields,
    }
