"""Career Recommendation Module for CareerPath AI."""

from __future__ import annotations

from typing import Any, Dict, List

from agent.decision_engine import DecisionEngine
from agent.knowledge_base import KnowledgeBase
from models.student import StudentProfile


class CareerRecommender:
    """Evaluates all careers and returns the top N ranked recommendations with explanations."""

    def __init__(self, knowledge_base: KnowledgeBase, decision_engine: DecisionEngine) -> None:
        self.kb = knowledge_base
        self.engine = decision_engine

    def recommend(self, student: StudentProfile, top_n: int = 5) -> List[Dict[str, Any]]:
        """Evaluate all careers and return top N recommendations."""
        careers = self.kb.get_all_careers()
        ranked = self.engine.evaluate_all_careers(student, careers)
        return ranked[:top_n]
