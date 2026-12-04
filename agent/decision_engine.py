"""Decision-Making Engine for CareerPath AI.

Implements weighted multi-criteria career compatibility scoring
using traditional AI reasoning and normalized proficiency comparisons.
"""

from __future__ import annotations

from typing import Any, Dict, List

from models.student import StudentProfile
from utils.calculations import classify_match_category, normalize_score


class DecisionEngine:
    """Evaluates student compatibility against all careers in the knowledge base."""

    WEIGHTS = {
        "technical_skill_match": 0.40,
        "interest_match": 0.25,
        "soft_skill_match": 0.15,
        "academic_relevance": 0.10,
        "career_preference_match": 0.10,
    }

    def evaluate_career(self, student: StudentProfile, career: Dict[str, Any]) -> Dict[str, Any]:
        """Compute compatibility score and full explainable breakdown for one career."""
        tech_score, matching_skills, missing_skills, skill_gaps = self._score_technical_skills(
            student.technical_skills, career.get("required_technical_skills", {})
        )
        interest_score, matched_interests = self._score_interests(
            student.interests, career.get("relevant_interests", [])
        )
        soft_score = self._score_soft_skills(
            student.soft_skills, career.get("preferred_soft_skills", {})
        )
        academic_score = self._score_academic_relevance(student, career)
        preference_score = self._score_career_preferences(student, career)

        contributions = {
            "technical_skill_match": round(tech_score * self.WEIGHTS["technical_skill_match"], 2),
            "interest_match": round(interest_score * self.WEIGHTS["interest_match"], 2),
            "soft_skill_match": round(soft_score * self.WEIGHTS["soft_skill_match"], 2),
            "academic_relevance": round(academic_score * self.WEIGHTS["academic_relevance"], 2),
            "career_preference_match": round(preference_score * self.WEIGHTS["career_preference_match"], 2),
        }

        total_score = normalize_score(sum(contributions.values()))
        match_category = classify_match_category(total_score)

        reasons = self._build_reasons(
            matching_skills, matched_interests, soft_score, academic_score, preference_score
        )
        improvements = self._build_improvements(skill_gaps, missing_skills, interest_score)

        return {
            "career_name": career["career_name"],
            "domain": career.get("domain", "General"),
            "description": career.get("description", ""),
            "compatibility_score": total_score,
            "match_category": match_category,
            "component_scores": {
                "technical_skill_match": tech_score,
                "interest_match": interest_score,
                "soft_skill_match": soft_score,
                "academic_relevance": academic_score,
                "career_preference_match": preference_score,
            },
            "weighted_contributions": contributions,
            "matching_skills": matching_skills,
            "missing_skills": missing_skills,
            "skill_gaps": skill_gaps,
            "matched_interests": matched_interests,
            "reasons": reasons,
            "areas_for_improvement": improvements,
        }

    def evaluate_all_careers(
        self, student: StudentProfile, careers: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Evaluate and dynamically rank all careers from highest to lowest compatibility."""
        evaluations = [self.evaluate_career(student, c) for c in careers]
        evaluations.sort(key=lambda x: x["compatibility_score"], reverse=True)
        for idx, item in enumerate(evaluations, start=1):
            item["rank"] = idx
        return evaluations

    # ------------------------------------------------------------------
    # Component Scoring Methods (All normalized 0 - 100)
    # ------------------------------------------------------------------
    def _score_technical_skills(
        self, student_skills: Dict[str, int], required_skills: Dict[str, int]
    ) -> tuple[float, List[Dict[str, Any]], List[str], List[Dict[str, Any]]]:
        if not required_skills:
            return 0.0, [], [], []

        student_lower = {k.lower(): v for k, v in student_skills.items()}
        ratios: List[float] = []
        matching: List[Dict[str, Any]] = []
        missing: List[str] = []
        gaps: List[Dict[str, Any]] = []

        for req_skill, req_prof in required_skills.items():
            req_val = max(1, int(req_prof))
            cur_val = student_lower.get(req_skill.lower(), 0)
            ratio = min(1.0, cur_val / req_val)
            ratios.append(ratio * 100.0)

            if cur_val > 0:
                matching.append(
                    {
                        "skill_name": req_skill,
                        "current_proficiency": cur_val,
                        "required_proficiency": req_val,
                    }
                )
            else:
                missing.append(req_skill)

            if cur_val < req_val:
                gaps.append(
                    {
                        "skill_name": req_skill,
                        "current_proficiency": cur_val,
                        "required_proficiency": req_val,
                        "gap": req_val - cur_val,
                    }
                )

        score = normalize_score(sum(ratios) / len(ratios))
        return score, matching, missing, gaps

    def _score_interests(
        self, student_interests: List[str], career_interests: List[str]
    ) -> tuple[float, List[str]]:
        if not career_interests or not student_interests:
            return 0.0, []
        student_set = {i.lower() for i in student_interests}
        matched = [ci for ci in career_interests if ci.lower() in student_set]
        score = normalize_score((len(matched) / len(career_interests)) * 100.0)
        return score, matched

    def _score_soft_skills(
        self, student_soft: Dict[str, int], preferred_soft: Dict[str, int]
    ) -> float:
        if not preferred_soft:
            return 0.0
        student_lower = {k.lower(): v for k, v in student_soft.items()}
        ratios: List[float] = []
        for skill, req_prof in preferred_soft.items():
            req_val = max(1, int(req_prof))
            cur_val = student_lower.get(skill.lower(), 0)
            ratios.append(min(1.0, cur_val / req_val) * 100.0)
        return normalize_score(sum(ratios) / len(ratios))

    def _score_academic_relevance(self, student: StudentProfile, career: Dict[str, Any]) -> float:
        relevant_degrees = [d.lower() for d in career.get("relevant_degrees", [])]
        if not relevant_degrees:
            return 50.0

        academic_text = " ".join(
            [
                student.degree,
                student.specialization,
                student.academic_interests,
                student.academic_strengths,
            ]
        ).lower()

        if not academic_text.strip():
            return 30.0

        matches = sum(1 for deg in relevant_degrees if deg in academic_text)
        if matches >= 2:
            return 100.0
        if matches == 1:
            return 80.0
        if career.get("domain", "").lower() in academic_text:
            return 70.0
        return 40.0

    def _score_career_preferences(self, student: StudentProfile, career: Dict[str, Any]) -> float:
        score = 0.0
        if student.preferred_work_type:
            pref_types = [p.lower() for p in career.get("preferred_work_types", [])]
            if student.preferred_work_type.lower() in pref_types:
                score += 40.0
            else:
                score += 15.0

        if student.collaboration_style:
            if student.collaboration_style.lower() == career.get("collaboration_style", "").lower():
                score += 30.0
            else:
                score += 10.0

        if student.work_orientation:
            if student.work_orientation.lower() == career.get("work_orientation", "").lower():
                score += 30.0
            else:
                score += 10.0

        return normalize_score(score)

    # ------------------------------------------------------------------
    # Explainability Helpers
    # ------------------------------------------------------------------
    def _build_reasons(
        self,
        matching_skills: List[Dict[str, Any]],
        matched_interests: List[str],
        soft_score: float,
        academic_score: float,
        preference_score: float,
    ) -> List[str]:
        reasons: List[str] = []
        strong_skills = [
            s["skill_name"]
            for s in matching_skills
            if s["current_proficiency"] >= s["required_proficiency"] * 0.75
        ]
        if strong_skills:
            reasons.append(f"Strong foundation in: {', '.join(strong_skills)}.")
        elif matching_skills:
            reasons.append(
                f"Existing familiarity with: {', '.join(s['skill_name'] for s in matching_skills)}."
            )

        if matched_interests:
            reasons.append(f"Aligned interests: {', '.join(matched_interests)}.")
        if soft_score >= 70:
            reasons.append("Strong soft skills alignment for this role.")
        if academic_score >= 75:
            reasons.append("Academic background aligns well with career requirements.")
        if preference_score >= 75:
            reasons.append("Matches your preferred work style and orientation.")
        if not reasons:
            reasons.append("Baseline compatibility based on your current profile.")
        return reasons

    def _build_improvements(
        self,
        skill_gaps: List[Dict[str, Any]],
        missing_skills: List[str],
        interest_score: float,
    ) -> List[str]:
        improvements: List[str] = []
        if missing_skills:
            improvements.append(f"Acquire missing core skills: {', '.join(missing_skills)}.")
        partial_gaps = [g["skill_name"] for g in skill_gaps if g["current_proficiency"] > 0]
        if partial_gaps:
            improvements.append(f"Strengthen proficiency in: {', '.join(partial_gaps)}.")
        if interest_score < 50:
            improvements.append("Explore projects in this domain to validate your interest.")
        return improvements
