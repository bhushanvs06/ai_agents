"""Central Agent Controller for CareerPath AI.

Coordinates Perception, Knowledge Base, Decision Engine, Recommender,
Skill Gap Analyzer, Roadmap Generator, and Feedback Manager.
Completely independent of Streamlit.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from agent.decision_engine import DecisionEngine
from agent.feedback import FeedbackManager
from agent.knowledge_base import KnowledgeBase
from agent.perception import PerceptionModule
from agent.recommender import CareerRecommender
from agent.roadmap import RoadmapGenerator
from agent.skill_gap import SkillGapAnalyzer
from database.db import DatabaseManager
from models.student import StudentProfile


class AgentController:
    """Central coordinator for the Intelligent Career Recommendation Agent."""

    def __init__(
        self,
        db_path: Optional[str] = None,
        careers_path: Optional[str] = None,
    ) -> None:
        self.db = DatabaseManager(db_path=db_path)
        self.kb = KnowledgeBase(careers_path=careers_path)
        self.db.sync_knowledge_base(self.kb.get_all_careers())

        self.perception = PerceptionModule()
        self.decision_engine = DecisionEngine()
        self.recommender = CareerRecommender(self.kb, self.decision_engine)
        self.skill_gap_analyzer = SkillGapAnalyzer()
        self.roadmap_generator = RoadmapGenerator()
        self.feedback_manager = FeedbackManager(self.db)

    def save_and_process_profile(self, raw_data: Dict[str, Any]) -> tuple[int, StudentProfile]:
        """Validate raw input via Perception, persist to SQLite, and return (student_id, StudentProfile)."""
        profile = self.perception.process_input(raw_data)
        db_payload = {
            "student_identifier": profile.student_identifier,
            "name": profile.name,
            "education_level": profile.education_level,
            "degree": profile.degree,
            "specialization": profile.specialization,
            "academic_interests": profile.academic_interests,
            "academic_strengths": profile.academic_strengths,
            "preferred_work_type": profile.preferred_work_type,
            "preferred_domains": profile.preferred_domains,
            "collaboration_style": profile.collaboration_style,
            "work_orientation": profile.work_orientation,
            "completed_projects": profile.completed_projects,
            "experience_summary": profile.experience_summary,
            "skills": profile.all_skills_list(),
            "interests": profile.interests,
        }
        student_id = self.db.upsert_student_profile(db_payload)
        self.feedback_manager.record_profile_update(
            student_id, f"Saved profile for {profile.name} ({len(profile.technical_skills)} technical skills)."
        )
        return student_id, profile

    def load_student_profile(self, student_identifier: str = "default_student") -> Optional[tuple[int, StudentProfile]]:
        """Load student profile from SQLite and structure via Perception."""
        raw = self.db.get_student_profile(student_identifier)
        if not raw:
            return None
        return int(raw["id"]), self.perception.process_input(raw)

    def analyze_career_profile(
        self, student_identifier: str = "default_student", top_n: int = 5
    ) -> List[Dict[str, Any]]:
        """Run full career compatibility evaluation, save top N recommendations, and return them."""
        loaded = self.load_student_profile(student_identifier)
        if not loaded:
            return []
        student_id, profile = loaded
        top_recs = self.recommender.recommend(profile, top_n=top_n)
        self.db.save_recommendations(student_id, top_recs)
        return top_recs

    def get_saved_recommendations(self, student_identifier: str = "default_student") -> List[Dict[str, Any]]:
        loaded = self.load_student_profile(student_identifier)
        if not loaded:
            return []
        student_id, _ = loaded
        return self.db.get_recommendations(student_id)

    def analyze_skill_gaps(
        self, career_name: str, student_identifier: str = "default_student"
    ) -> Optional[Dict[str, Any]]:
        """Analyze skill gaps for a specific career and persist results."""
        loaded = self.load_student_profile(student_identifier)
        career = self.kb.get_career(career_name)
        if not loaded or not career:
            return None
        student_id, profile = loaded
        result = self.skill_gap_analyzer.analyze(profile, career)
        self.db.save_skill_gaps(student_id, career_name, result["all_skills"])
        return result

    def generate_roadmap(
        self, career_name: str, student_identifier: str = "default_student"
    ) -> Optional[Dict[str, Any]]:
        """Generate or update a personalized learning roadmap for the selected career."""
        loaded = self.load_student_profile(student_identifier)
        career = self.kb.get_career(career_name)
        if not loaded or not career:
            return None
        student_id, profile = loaded
        gap_result = self.skill_gap_analyzer.analyze(profile, career)
        phases = self.roadmap_generator.generate(gap_result, career)
        self.db.save_roadmap(student_id, career_name, phases)
        return self.db.get_roadmap(student_id, career_name)

    def update_skill_and_adapt(
        self,
        skill_name: str,
        new_proficiency: int,
        category: str = "Technical",
        student_identifier: str = "default_student",
    ) -> List[Dict[str, Any]]:
        """Update a skill, log feedback, and immediately recalculate recommendations."""
        loaded = self.load_student_profile(student_identifier)
        if not loaded:
            return []
        student_id, _ = loaded
        self.feedback_manager.record_skill_update(student_id, skill_name, new_proficiency, category)
        return self.analyze_career_profile(student_identifier=student_identifier)

    def toggle_milestone(
        self,
        milestone_id: int,
        phase_title: str,
        is_completed: bool,
        student_identifier: str = "default_student",
    ) -> Optional[float]:
        loaded = self.load_student_profile(student_identifier)
        if not loaded:
            return None
        student_id, _ = loaded
        return self.feedback_manager.record_milestone_completion(
            student_id, milestone_id, phase_title, is_completed
        )
