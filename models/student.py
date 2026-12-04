"""Student profile data model."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List


@dataclass
class StudentProfile:
    """Structured representation of a student's profile for the AI agent."""

    student_identifier: str = "default_student"
    name: str = "Student"
    education_level: str = "Undergraduate"
    degree: str = ""
    specialization: str = ""
    academic_interests: str = ""
    academic_strengths: str = ""
    preferred_work_type: str = "Development-oriented"
    preferred_domains: str = ""
    collaboration_style: str = "Collaborative"
    work_orientation: str = "Development"
    completed_projects: str = ""
    experience_summary: str = ""
    technical_skills: Dict[str, int] = field(default_factory=dict)
    soft_skills: Dict[str, int] = field(default_factory=dict)
    interests: List[str] = field(default_factory=list)

    def all_skills_list(self) -> List[Dict[str, object]]:
        """Return combined list of technical and soft skill dicts for persistence."""
        items: List[Dict[str, object]] = []
        for name, prof in self.technical_skills.items():
            items.append(
                {
                    "skill_name": name,
                    "skill_category": "Technical",
                    "proficiency": prof,
                }
            )
        for name, prof in self.soft_skills.items():
            items.append(
                {
                    "skill_name": name,
                    "skill_category": "Soft",
                    "proficiency": prof,
                }
            )
        return items
