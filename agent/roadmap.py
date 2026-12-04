"""Personalized Learning Roadmap Module for CareerPath AI."""

from __future__ import annotations

from typing import Any, Dict, List


class RoadmapGenerator:
    """Generates dependency-aware, goal-oriented learning roadmaps from skill gaps."""

    # Dependency ordering: foundational skills come before advanced skills
    SKILL_ORDER_PRIORITY = {
        "HTML & CSS": 1,
        "Git": 2,
        "Linux": 3,
        "Networking": 4,
        "Python": 5,
        "Java": 5,
        "JavaScript": 6,
        "Data Structures & Algorithms": 7,
        "SQL": 8,
        "Database Design": 9,
        "Mathematics": 10,
        "Statistics": 11,
        "Excel / Spreadsheets": 12,
        "Data Visualization": 13,
        "APIs": 14,
        "React / Frontend Frameworks": 15,
        "User Research": 16,
        "Wireframing & Prototyping": 17,
        "UI/UX Design": 18,
        "Cybersecurity Fundamentals": 19,
        "Docker & Containers": 20,
        "Cloud Platforms": 21,
        "CI/CD": 22,
        "Machine Learning": 23,
        "Deep Learning": 24,
        "MLOps": 25,
        "Testing & Debugging": 26,
    }

    def generate(
        self, skill_gap_result: Dict[str, Any], career: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Build dynamic learning phases only for skills with gaps > 0, plus a capstone phase."""
        actionable = [
            s for s in skill_gap_result.get("all_skills", []) if s.get("gap", 0) > 0
        ]

        # Sort by foundational dependency order, then by gap size
        actionable.sort(
            key=lambda s: (
                self.SKILL_ORDER_PRIORITY.get(s["skill_name"], 50),
                -s["gap"],
            )
        )

        phases: List[Dict[str, Any]] = []
        beginner_projects = career.get("beginner_projects", ["Domain Capstone Project"])

        for idx, item in enumerate(actionable, start=1):
            skill = item["skill_name"]
            gap = item["gap"]
            req = item["required_proficiency"]
            cur = item["current_proficiency"]

            weeks = max(1, min(6, (gap + 14) // 15))
            duration = f"{weeks} week{'s' if weeks > 1 else ''}"

            if cur == 0:
                title = f"{skill} Fundamentals"
                activities = (
                    f"Complete structured tutorials on {skill}, solve 10+ foundational exercises, "
                    f"and build small practice scripts."
                )
            else:
                title = f"Advancing {skill} (Level {cur} → {req})"
                activities = (
                    f"Review intermediate/advanced {skill} concepts, refactor existing code, "
                    f"and complete targeted problem sets."
                )

            project = beginner_projects[(idx - 1) % len(beginner_projects)]
            criteria = f"Reach {req}/100 proficiency in {skill} and pass self-assessment."

            phases.append(
                {
                    "phase_number": idx,
                    "phase_title": title,
                    "skill_name": skill,
                    "duration": duration,
                    "practice_activities": activities,
                    "mini_project": project,
                    "completion_criteria": criteria,
                }
            )

        # Always include a final integration/capstone phase
        capstone_num = len(phases) + 1
        phases.append(
            {
                "phase_number": capstone_num,
                "phase_title": f"Build a Complete {career['career_name']} Capstone Project",
                "skill_name": "System Integration",
                "duration": "2 weeks",
                "practice_activities": (
                    f"Combine all acquired skills to design, implement, test, and document "
                    f"a portfolio-ready {career['career_name']} project."
                ),
                "mini_project": beginner_projects[0] if beginner_projects else "Capstone Project",
                "completion_criteria": "Project deployed/documented with README and verified functionality.",
            }
        )

        return phases
