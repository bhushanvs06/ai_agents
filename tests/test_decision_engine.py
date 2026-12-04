"""Unit tests for DecisionEngine."""

from agent.decision_engine import DecisionEngine
from agent.knowledge_base import KnowledgeBase
from agent.perception import PerceptionModule


def test_weighted_compatibility_formula():
    kb = KnowledgeBase()
    engine = DecisionEngine()
    perception = PerceptionModule()

    profile = perception.process_input(
        {
            "name": "Test Student",
            "degree": "BTech AIML",
            "technical_skills": {"Python": 85, "Mathematics": 80, "Statistics": 75, "Machine Learning": 85, "Deep Learning": 70, "MLOps": 65, "Git": 65},
            "soft_skills": {"Problem-solving": 85, "Analytical thinking": 85, "Teamwork": 70},
            "interests": ["Artificial Intelligence", "Data Science", "Software Development", "Research"],
            "preferred_work_type": "Development-oriented",
            "collaboration_style": "Collaborative",
            "work_orientation": "Development",
        }
    )

    ml_career = kb.get_career("Machine Learning Engineer")
    result = engine.evaluate_career(profile, ml_career)

    assert result["compatibility_score"] >= 90.0
    assert result["match_category"] == "Excellent Match"
    assert len(result["missing_skills"]) == 0


def test_empty_and_invalid_profile_handled_gracefully():
    kb = KnowledgeBase()
    engine = DecisionEngine()
    perception = PerceptionModule()

    profile = perception.process_input(
        {
            "technical_skills": {"Python": "invalid", "SQL": -20, "Git": 250},
            "interests": [],
        }
    )
    assert profile.technical_skills["Python"] == 0
    assert profile.technical_skills["SQL"] == 0
    assert profile.technical_skills["Git"] == 100

    ranked = engine.evaluate_all_careers(profile, kb.get_all_careers())
    assert len(ranked) == 12
    for item in ranked:
        assert 0.0 <= item["compatibility_score"] <= 100.0
