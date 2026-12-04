"""End-to-End & SQLite Persistence tests."""

from agent.agent_controller import AgentController


def test_end_to_end_workflow_and_persistence(tmp_path):
    db_file = tmp_path / "test_careerpath.db"
    controller = AgentController(db_path=str(db_file))

    # 1. Create sample student profile (Acceptance Criteria profile)
    student_id, _ = controller.save_and_process_profile(
        {
            "student_identifier": "e2e_student",
            "name": "Priya Verma",
            "education_level": "Undergraduate",
            "degree": "BTech AIML",
            "specialization": "Artificial Intelligence",
            "technical_skills": {
                "Python": 80,
                "Java": 50,
                "SQL": 40,
                "Mathematics": 75,
                "Machine Learning": 30,
            },
            "soft_skills": {"Communication": 70, "Problem-solving": 85},
            "interests": ["Artificial Intelligence", "Software Development", "Data Science"],
        }
    )
    assert student_id > 0

    # 2. Run career analysis
    recs_before = controller.analyze_career_profile("e2e_student")
    assert len(recs_before) == 5
    top_before = recs_before[0]["career_name"]

    # 3. Skill gap analysis
    gap_res = controller.analyze_skill_gaps(top_before, "e2e_student")
    assert gap_res is not None

    # 4. Generate roadmap and mark milestone completed
    roadmap = controller.generate_roadmap(top_before, "e2e_student")
    assert roadmap is not None
    assert len(roadmap["milestones"]) >= 1
    first_ms = roadmap["milestones"][0]
    pct = controller.toggle_milestone(first_ms["id"], first_ms["phase_title"], True, "e2e_student")
    assert pct is not None and pct > 0.0

    # 5. Update skill proficiency and verify adaptation
    recs_after = controller.update_skill_and_adapt("Machine Learning", 90, "Technical", "e2e_student")
    assert len(recs_after) == 5
    ml_before = next((r["compatibility_score"] for r in recs_before if r["career_name"] == "Machine Learning Engineer"), 0)
    ml_after = next((r["compatibility_score"] for r in recs_after if r["career_name"] == "Machine Learning Engineer"), 0)
    assert ml_after >= ml_before

    # 6. Simulate application restart with new AgentController instance
    restarted_controller = AgentController(db_path=str(db_file))
    reloaded = restarted_controller.load_student_profile("e2e_student")
    assert reloaded is not None
    _, reloaded_profile = reloaded
    assert reloaded_profile.technical_skills["Machine Learning"] == 90
    reloaded_roadmap = restarted_controller.db.get_roadmap(student_id, top_before)
    assert reloaded_roadmap["completion_percentage"] == pct
