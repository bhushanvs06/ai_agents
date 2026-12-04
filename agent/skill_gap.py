"""Skill Gap Analysis Module for CareerPath AI."""

from __future__ import annotations

from typing import Any, Dict, List

from models.student import StudentProfile


class SkillGapAnalyzer:
    """Identifies skill gaps, severity, and recommended learning order for a target career."""

    def analyze(self, student: StudentProfile, career: Dict[str, Any]) -> Dict[str, Any]:
        """Compare student's current technical skills against career requirements."""
        required_skills: Dict[str, int] = career.get("required_technical_skills", {})
        student_lower = {k.lower(): v for k, v in student.technical_skills.items()}

        met_skills: List[Dict[str, Any]] = []
        needs_improvement: List[Dict[str, Any]] = []
        missing_skills: List[Dict[str, Any]] = []
        all_gaps: List[Dict[str, Any]] = []

        for skill_name, req_prof in required_skills.items():
            req_val = int(req_prof)
            cur_val = int(student_lower.get(skill_name.lower(), 0))
            gap = max(0, req_val - cur_val)

            if gap == 0:
                status = "Met"
                severity = "None"
            elif cur_val == 0:
                status = "Missing"
                severity = "Critical" if req_val >= 75 else "High"
            elif gap >= 30:
                status = "Needs Improvement"
                severity = "High"
            elif gap >= 15:
                status = "Needs Improvement"
                severity = "Moderate"
            else:
                status = "Needs Improvement"
                severity = "Low"

            entry = {
                "skill_name": skill_name,
                "current_proficiency": cur_val,
                "required_proficiency": req_val,
                "gap": gap,
                "status": status,
                "severity": severity,
            }
            all_gaps.append(entry)

            if status == "Met":
                met_skills.append(entry)
            elif status == "Missing":
                missing_skills.append(entry)
            else:
                needs_improvement.append(entry)

        # Sort actionable gaps by largest gap first
        actionable = sorted(
            missing_skills + needs_improvement,
            key=lambda x: (-x["gap"], -x["required_proficiency"]),
        )

        return {
            "career_name": career["career_name"],
            "all_skills": all_gaps,
            "met_skills": met_skills,
            "needs_improvement": needs_improvement,
            "missing_skills": missing_skills,
            "recommended_learning_order": [g["skill_name"] for g in actionable],
            "total_gaps": len(actionable),
        }
