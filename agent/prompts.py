"""Load and inspect the versioned professional production prompt library."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

PROMPT_FILE = Path(__file__).resolve().parent / "data" / "production_prompts.json"


def load_prompt_system() -> dict[str, Any]:
    """Load the checked-in prompt system and validate its essential contract."""
    data = json.loads(PROMPT_FILE.read_text(encoding="utf-8"))
    departments = data.get("departments")
    if not isinstance(departments, list) or len(departments) != 12:
        raise ValueError("Prompt system must contain exactly 12 departments")
    ids = [item.get("id") for item in departments]
    if len(set(ids)) != 12 or any(not value for value in ids):
        raise ValueError("Department IDs must be present and unique")
    if data.get("publishing_policy", {}).get("enabled") is not False:
        raise ValueError("Publishing must remain disabled in the prompt system")
    if data.get("publishing_policy", {}).get("automatic_upload") is not False:
        raise ValueError("Automatic upload must remain disabled")
    return data


def get_department_prompt(department_id: str) -> dict[str, Any]:
    """Return one department by its stable ID or raise KeyError."""
    data = load_prompt_system()
    for department in data["departments"]:
        if department["id"] == department_id:
            return department
    raise KeyError(department_id)
