"""Unit tests for RoadmapGenerator."""

from agent.knowledge_base import KnowledgeBase
from agent.perception import PerceptionModule
from agent.roadmap import RoadmapGenerator
from agent.skill_gap import SkillGapAnalyzer


def test_roadmap_dependency_ordering_and_dynamic_phases():
    kb = KnowledgeBase()
    analyzer = SkillGapAnalyzer()
    generator = RoadmapGenerator()
    perception = PerceptionModule()

    profile = perception.process_input(
        {
            "technical_skills": {"Git": 70, "Python": 60}
        }
    )
    backend = kb.get_career("Backend Developer")
    gap_result = analyzer.analyze(profile, backend)
    phases = generator.generate(gap_result, backend)

    skills_in_roadmap = [p["skill_name"] for p in phases]
    assert "Git" not in skills_in_roadmap  # Already mastered
    assert "SQL" in skills_in_roadmap
    assert "APIs" in skills_in_roadmap
    # SQL should come before APIs in dependency order
    assert skills_in_roadmap.index("SQL") < skills_in_roadmap.index("APIs")
    assert "Capstone" in phases[-1]["phase_title"]
