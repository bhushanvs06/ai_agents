"""Feedback and Adaptation Module for CareerPath AI."""

from __future__ import annotations

from typing import Any, Dict, List

from database.db import DatabaseManager


class FeedbackManager:
    """Processes student updates and logs adaptation events."""

    def __init__(self, db: DatabaseManager) -> None:
        self.db = db

    def record_skill_update(
        self, student_id: int, skill_name: str, new_proficiency: int, category: str = "Technical"
    ) -> None:
        self.db.upsert_single_skill(student_id, skill_name, new_proficiency, category)
        self.db.log_feedback(
            student_id,
            "SKILL_UPDATE",
            f"Updated {skill_name} ({category}) proficiency to {new_proficiency}/100.",
        )

    def record_milestone_completion(
        self, student_id: int, milestone_id: int, phase_title: str, is_completed: bool
    ) -> float | None:
        pct = self.db.toggle_milestone(milestone_id, is_completed)
        status_str = "completed" if is_completed else "incomplete"
        self.db.log_feedback(
            student_id,
            "MILESTONE_UPDATE",
            f"Marked '{phase_title}' as {status_str}.",
        )
        return pct

    def record_profile_update(self, student_id: int, summary: str) -> None:
        self.db.log_feedback(student_id, "PROFILE_UPDATE", summary)

    def get_recent_feedback(self, student_id: int, limit: int = 10) -> List[Dict[str, Any]]:
        return self.db.get_feedback_history(student_id, limit=limit)
