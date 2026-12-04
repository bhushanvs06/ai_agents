"""Perception Module for CareerPath AI.

Collects, validates, and structures raw student profile data
before passing it to the Decision-Making Engine.
"""

from __future__ import annotations

from typing import Any, Dict, List

from models.student import StudentProfile
from utils.validators import sanitize_interests_list, sanitize_skills_dict


class PerceptionModule:
    """Transforms raw student inputs into a validated StudentProfile."""

    SOFT_SKILL_NAMES = {
        "communication",
        "problem-solving",
        "teamwork",
        "leadership",
        "analytical thinking",
    }

    def process_input(self, raw_data: Dict[str, Any]) -> StudentProfile:
        """Validate and structure raw profile dictionary into StudentProfile."""
        if not isinstance(raw_data, dict):
            raw_data = {}

        identifier = str(raw_data.get("student_identifier", "default_student")).strip() or "default_student"
        name = str(raw_data.get("name", "Student")).strip() or "Student"

        # Support both separate dicts (technical_skills, soft_skills) and DB flat list (skills)
        tech_skills = sanitize_skills_dict(raw_data.get("technical_skills"))
        soft_skills = sanitize_skills_dict(raw_data.get("soft_skills"))

        flat_skills: List[Dict[str, Any]] = raw_data.get("skills", [])
        if isinstance(flat_skills, list):
            for item in flat_skills:
                if not isinstance(item, dict):
                    continue
                s_name = str(item.get("skill_name", "")).strip()
                if not s_name:
                    continue
                cat = str(item.get("skill_category", "Technical")).strip().lower()
                prof = item.get("proficiency", 0)
                if cat == "soft" or s_name.lower() in self.SOFT_SKILL_NAMES:
                    soft_skills.update(sanitize_skills_dict({s_name: prof}))
                else:
                    tech_skills.update(sanitize_skills_dict({s_name: prof}))

        interests = sanitize_interests_list(raw_data.get("interests"))

        return StudentProfile(
            student_identifier=identifier,
            name=name,
            education_level=str(raw_data.get("education_level", "Undergraduate")).strip() or "Undergraduate",
            degree=str(raw_data.get("degree", "")).strip(),
            specialization=str(raw_data.get("specialization", "")).strip(),
            academic_interests=str(raw_data.get("academic_interests", "")).strip(),
            academic_strengths=str(raw_data.get("academic_strengths", "")).strip(),
            preferred_work_type=str(raw_data.get("preferred_work_type", "Development-oriented")).strip(),
            preferred_domains=str(raw_data.get("preferred_domains", "")).strip(),
            collaboration_style=str(raw_data.get("collaboration_style", "Collaborative")).strip(),
            work_orientation=str(raw_data.get("work_orientation", "Development")).strip(),
            completed_projects=str(raw_data.get("completed_projects", "")).strip(),
            experience_summary=str(raw_data.get("experience_summary", "")).strip(),
            technical_skills=tech_skills,
            soft_skills=soft_skills,
            interests=interests,
        )
