"""Unit tests for SkillGapAnalyzer."""

from agent.knowledge_base import KnowledgeBase
from agent.perception import PerceptionModule
from agent.skill_gap import SkillGapAnalyzer


def test_skill_gap_calculation_and_mastered_exclusion():
    kb = KnowledgeBase()
    analyzer = SkillGapAnalyzer()
    perception = PerceptionModule()

    profile = perception.process_input(
        {
            "technical_skills": {
                "Python": 75,
                "SQL": 40,
                "APIs": 30,
                "Database Design": 45,
                "Git": 70,
            }
        }
    )

    backend = kb.get_career("Backend Developer")
    result = analyzer.analyze(profile, backend)

    met_names = [s["skill_name"] for s in result["met_skills"]]
    assert "Git" in met_names
    assert "Git" not in result["recommended_learning_order"]

    gaps_by_name = {s["skill_name"]: s["gap"] for s in result["all_skills"]}
    assert gaps_by_name["Python"] == 5
    assert gaps_by_name["SQL"] == 35
    assert gaps_by_name["APIs"] == 50
    assert result["recommended_learning_order"][0] == "APIs"
