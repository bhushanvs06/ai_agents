"""Unit tests for CareerRecommender."""

from agent.decision_engine import DecisionEngine
from agent.knowledge_base import KnowledgeBase
from agent.perception import PerceptionModule
from agent.recommender import CareerRecommender


def test_recommender_returns_top_five_ranked():
    kb = KnowledgeBase()
    engine = DecisionEngine()
    recommender = CareerRecommender(kb, engine)
    perception = PerceptionModule()

    profile = perception.process_input(
        {
            "technical_skills": {"Python": 80, "Java": 50, "SQL": 40, "Mathematics": 75, "Machine Learning": 30},
            "soft_skills": {"Communication": 70, "Problem-solving": 85},
            "interests": ["Artificial Intelligence", "Software Development", "Data Science"],
        }
    )

    recs = recommender.recommend(profile, top_n=5)
    assert len(recs) == 5
    scores = [r["compatibility_score"] for r in recs]
    assert scores == sorted(scores, reverse=True)
    for r in recs:
        assert len(r["reasons"]) >= 1
