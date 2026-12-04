"""Input validation helpers."""

from __future__ import annotations

from typing import Any, Dict, List


def clamp_proficiency(value: Any) -> int:
    """Clamp a proficiency value to [0, 100], returning 0 for invalid values."""
    try:
        num = int(float(value))
    except (TypeError, ValueError):
        return 0
    return max(0, min(100, num))


def sanitize_skills_dict(skills: Dict[str, Any] | None) -> Dict[str, int]:
    """Normalize skill names and clamp proficiencies to [0, 100]."""
    if not isinstance(skills, dict):
        return {}
    cleaned: Dict[str, int] = {}
    for k, v in skills.items():
        name = str(k).strip()
        if name:
            cleaned[name] = clamp_proficiency(v)
    return cleaned


def sanitize_interests_list(interests: List[Any] | None) -> List[str]:
    """Deduplicate and strip interest strings."""
    if not isinstance(interests, list):
        return []
    seen = set()
    cleaned: List[str] = []
    for item in interests:
        val = str(item).strip()
        if val and val.lower() not in seen:
            seen.add(val.lower())
            cleaned.append(val)
    return cleaned
