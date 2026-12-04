"""Mathematical normalization and scoring helpers."""

from __future__ import annotations


def normalize_score(value: float, minimum: float = 0.0, maximum: float = 100.0) -> float:
    """Clamp and round a score to [minimum, maximum]."""
    return round(max(minimum, min(maximum, float(value))), 2)


def classify_match_category(score: float) -> str:
    """Map compatibility score to decision category."""
    if score >= 80.0:
        return "Excellent Match"
    if score >= 65.0:
        return "Strong Match"
    if score >= 45.0:
        return "Moderate Match"
    return "Low Match"
