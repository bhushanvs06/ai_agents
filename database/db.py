"""SQLite database management for CareerPath AI."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any, Dict, List, Optional


DEFAULT_DB_PATH = Path(__file__).resolve().parent.parent / "careerpath.db"
SCHEMA_PATH = Path(__file__).resolve().parent / "schema.sql"


class DatabaseManager:
    """Handles SQLite persistence with parameterized queries and schema initialization."""

    def __init__(self, db_path: Optional[str | Path] = None) -> None:
        self.db_path = str(db_path or DEFAULT_DB_PATH)
        self.initialize_database()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def initialize_database(self) -> None:
        """Create tables if they do not exist."""
        schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
        with self._connect() as conn:
            conn.executescript(schema_sql)

    # ------------------------------------------------------------------
    # Student Profile CRUD
    # ------------------------------------------------------------------
    def upsert_student_profile(self, profile: Dict[str, Any]) -> int:
        """Insert or update a student profile and return its database ID."""
        identifier = profile.get("student_identifier", "default_student").strip() or "default_student"
        with self._connect() as conn:
            existing = conn.execute(
                "SELECT id FROM student_profiles WHERE student_identifier = ?",
                (identifier,),
            ).fetchone()

            if existing:
                student_id = int(existing["id"])
                conn.execute(
                    """
                    UPDATE student_profiles
                    SET name = ?,
                        education_level = ?,
                        degree = ?,
                        specialization = ?,
                        academic_interests = ?,
                        academic_strengths = ?,
                        preferred_work_type = ?,
                        preferred_domains = ?,
                        collaboration_style = ?,
                        work_orientation = ?,
                        completed_projects = ?,
                        experience_summary = ?,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                    """,
                    (
                        profile.get("name", "Student"),
                        profile.get("education_level", "Undergraduate"),
                        profile.get("degree", ""),
                        profile.get("specialization", ""),
                        profile.get("academic_interests", ""),
                        profile.get("academic_strengths", ""),
                        profile.get("preferred_work_type", "Development-oriented"),
                        profile.get("preferred_domains", ""),
                        profile.get("collaboration_style", "Collaborative"),
                        profile.get("work_orientation", "Development"),
                        profile.get("completed_projects", ""),
                        profile.get("experience_summary", ""),
                        student_id,
                    ),
                )
            else:
                cur = conn.execute(
                    """
                    INSERT INTO student_profiles (
                        student_identifier, name, education_level, degree,
                        specialization, academic_interests, academic_strengths,
                        preferred_work_type, preferred_domains, collaboration_style,
                        work_orientation, completed_projects, experience_summary
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        identifier,
                        profile.get("name", "Student"),
                        profile.get("education_level", "Undergraduate"),
                        profile.get("degree", ""),
                        profile.get("specialization", ""),
                        profile.get("academic_interests", ""),
                        profile.get("academic_strengths", ""),
                        profile.get("preferred_work_type", "Development-oriented"),
                        profile.get("preferred_domains", ""),
                        profile.get("collaboration_style", "Collaborative"),
                        profile.get("work_orientation", "Development"),
                        profile.get("completed_projects", ""),
                        profile.get("experience_summary", ""),
                    ),
                )
                student_id = int(cur.lastrowid)

            # Sync technical + soft skills without duplicates
            skills: List[Dict[str, Any]] = profile.get("skills", [])
            self._sync_skills(conn, student_id, skills)

            # Sync interests without duplicates
            interests: List[str] = profile.get("interests", [])
            self._sync_interests(conn, student_id, interests)

            return student_id

    def _sync_skills(
        self, conn: sqlite3.Connection, student_id: int, skills: List[Dict[str, Any]]
    ) -> None:
        conn.execute("DELETE FROM student_skills WHERE student_id = ?", (student_id,))
        seen = set()
        for skill in skills:
            name = str(skill.get("skill_name", "")).strip()
            if not name or name.lower() in seen:
                continue
            seen.add(name.lower())
            prof = max(0, min(100, int(skill.get("proficiency", 0))))
            cat = str(skill.get("skill_category", "Technical")).strip() or "Technical"
            conn.execute(
                """
                INSERT INTO student_skills (student_id, skill_name, skill_category, proficiency)
                VALUES (?, ?, ?, ?)
                """,
                (student_id, name, cat, prof),
            )

    def _sync_interests(
        self, conn: sqlite3.Connection, student_id: int, interests: List[str]
    ) -> None:
        conn.execute("DELETE FROM student_interests WHERE student_id = ?", (student_id,))
        seen = set()
        for interest in interests:
            name = str(interest).strip()
            if not name or name.lower() in seen:
                continue
            seen.add(name.lower())
            conn.execute(
                "INSERT INTO student_interests (student_id, interest_name) VALUES (?, ?)",
                (student_id, name),
            )

    def upsert_single_skill(
        self, student_id: int, skill_name: str, proficiency: int, category: str = "Technical"
    ) -> None:
        """Insert or update a single skill for a student."""
        prof = max(0, min(100, int(proficiency)))
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO student_skills (student_id, skill_name, skill_category, proficiency, updated_at)
                VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(student_id, skill_name) DO UPDATE SET
                    proficiency = excluded.proficiency,
                    skill_category = excluded.skill_category,
                    updated_at = CURRENT_TIMESTAMP
                """,
                (student_id, skill_name.strip(), category, prof),
            )

    def get_student_profile(self, student_identifier: str = "default_student") -> Optional[Dict[str, Any]]:
        """Retrieve a complete student profile with skills and interests."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM student_profiles WHERE student_identifier = ?",
                (student_identifier,),
            ).fetchone()
            if not row:
                return None
            profile = dict(row)
            student_id = profile["id"]

            skill_rows = conn.execute(
                "SELECT skill_name, skill_category, proficiency FROM student_skills WHERE student_id = ? ORDER BY skill_name",
                (student_id,),
            ).fetchall()
            profile["skills"] = [dict(r) for r in skill_rows]

            interest_rows = conn.execute(
                "SELECT interest_name FROM student_interests WHERE student_id = ? ORDER BY interest_name",
                (student_id,),
            ).fetchall()
            profile["interests"] = [r["interest_name"] for r in interest_rows]
            return profile

    def get_all_students(self) -> List[Dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT id, student_identifier, name, education_level, degree, updated_at FROM student_profiles ORDER BY updated_at DESC"
            ).fetchall()
            return [dict(r) for r in rows]

    # ------------------------------------------------------------------
    # Knowledge Base Persistence
    # ------------------------------------------------------------------
    def sync_knowledge_base(self, careers: List[Dict[str, Any]]) -> None:
        with self._connect() as conn:
            for career in careers:
                conn.execute(
                    """
                    INSERT INTO career_knowledge_base (career_name, domain, skill_level, description, career_json, updated_at)
                    VALUES (?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                    ON CONFLICT(career_name) DO UPDATE SET
                        domain = excluded.domain,
                        skill_level = excluded.skill_level,
                        description = excluded.description,
                        career_json = excluded.career_json,
                        updated_at = CURRENT_TIMESTAMP
                    """,
                    (
                        career["career_name"],
                        career.get("domain", "General"),
                        career.get("skill_level", "Intermediate"),
                        career.get("description", ""),
                        json.dumps(career),
                    ),
                )

    # ------------------------------------------------------------------
    # Recommendations Persistence
    # ------------------------------------------------------------------
    def save_recommendations(self, student_id: int, recommendations: List[Dict[str, Any]]) -> None:
        with self._connect() as conn:
            conn.execute("DELETE FROM career_recommendations WHERE student_id = ?", (student_id,))
            for idx, rec in enumerate(recommendations, start=1):
                conn.execute(
                    """
                    INSERT INTO career_recommendations (
                        student_id, career_name, compatibility_score,
                        technical_score, interest_score, soft_skill_score,
                        academic_score, preference_score, match_category,
                        rank_position, explanation_json
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        student_id,
                        rec["career_name"],
                        rec["compatibility_score"],
                        rec["component_scores"]["technical_skill_match"],
                        rec["component_scores"]["interest_match"],
                        rec["component_scores"]["soft_skill_match"],
                        rec["component_scores"]["academic_relevance"],
                        rec["component_scores"]["career_preference_match"],
                        rec["match_category"],
                        idx,
                        json.dumps(rec),
                    ),
                )

    def get_recommendations(self, student_id: int) -> List[Dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT explanation_json FROM career_recommendations
                WHERE student_id = ?
                ORDER BY rank_position ASC
                """,
                (student_id,),
            ).fetchall()
            return [json.loads(r["explanation_json"]) for r in rows]

    # ------------------------------------------------------------------
    # Skill Gap Persistence
    # ------------------------------------------------------------------
    def save_skill_gaps(self, student_id: int, career_name: str, gaps: List[Dict[str, Any]]) -> None:
        with self._connect() as conn:
            conn.execute(
                "DELETE FROM skill_gap_analysis WHERE student_id = ? AND career_name = ?",
                (student_id, career_name),
            )
            for idx, g in enumerate(gaps, start=1):
                conn.execute(
                    """
                    INSERT INTO skill_gap_analysis (
                        student_id, career_name, skill_name,
                        current_proficiency, required_proficiency,
                        gap_value, severity, priority_order
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        student_id,
                        career_name,
                        g["skill_name"],
                        g["current_proficiency"],
                        g["required_proficiency"],
                        g["gap"],
                        g["severity"],
                        idx,
                    ),
                )

    # ------------------------------------------------------------------
    # Learning Roadmap & Milestones Persistence
    # ------------------------------------------------------------------
    def save_roadmap(self, student_id: int, career_name: str, phases: List[Dict[str, Any]]) -> int:
        with self._connect() as conn:
            existing = conn.execute(
                "SELECT id FROM learning_roadmaps WHERE student_id = ? AND career_name = ?",
                (student_id, career_name),
            ).fetchone()

            # Preserve completion status of matching phase titles if updating
            completed_titles = set()
            if existing:
                old_id = int(existing["id"])
                old_rows = conn.execute(
                    "SELECT phase_title, is_completed FROM learning_milestones WHERE roadmap_id = ?",
                    (old_id,),
                ).fetchall()
                completed_titles = {r["phase_title"] for r in old_rows if r["is_completed"]}
                conn.execute("DELETE FROM learning_milestones WHERE roadmap_id = ?", (old_id,))
                roadmap_id = old_id
            else:
                cur = conn.execute(
                    """
                    INSERT INTO learning_roadmaps (student_id, career_name, total_phases, completion_percentage)
                    VALUES (?, ?, ?, 0.0)
                    """,
                    (student_id, career_name, len(phases)),
                )
                roadmap_id = int(cur.lastrowid)

            completed_count = 0
            for phase in phases:
                is_done = 1 if phase["phase_title"] in completed_titles else 0
                if is_done:
                    completed_count += 1
                conn.execute(
                    """
                    INSERT INTO learning_milestones (
                        roadmap_id, phase_number, phase_title, skill_name,
                        duration, practice_activities, mini_project,
                        completion_criteria, is_completed,
                        completed_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, CASE WHEN ? = 1 THEN CURRENT_TIMESTAMP ELSE NULL END)
                    """,
                    (
                        roadmap_id,
                        phase["phase_number"],
                        phase["phase_title"],
                        phase["skill_name"],
                        phase["duration"],
                        phase["practice_activities"],
                        phase["mini_project"],
                        phase["completion_criteria"],
                        is_done,
                        is_done,
                    ),
                )

            pct = round((completed_count / len(phases)) * 100.0, 2) if phases else 0.0
            conn.execute(
                """
                UPDATE learning_roadmaps
                SET total_phases = ?, completion_percentage = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
                """,
                (len(phases), pct, roadmap_id),
            )
            return roadmap_id

    def get_roadmap(self, student_id: int, career_name: str) -> Optional[Dict[str, Any]]:
        with self._connect() as conn:
            rm = conn.execute(
                "SELECT * FROM learning_roadmaps WHERE student_id = ? AND career_name = ?",
                (student_id, career_name),
            ).fetchone()
            if not rm:
                return None
            rm_dict = dict(rm)
            milestones = conn.execute(
                "SELECT * FROM learning_milestones WHERE roadmap_id = ? ORDER BY phase_number ASC",
                (rm_dict["id"],),
            ).fetchall()
            rm_dict["milestones"] = [dict(m) for m in milestones]
            return rm_dict

    def get_all_roadmaps(self, student_id: int) -> List[Dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM learning_roadmaps WHERE student_id = ? ORDER BY updated_at DESC",
                (student_id,),
            ).fetchall()
            return [dict(r) for r in rows]

    def toggle_milestone(self, milestone_id: int, is_completed: bool) -> Optional[float]:
        """Mark a milestone completed or incomplete and recalculate roadmap completion."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT roadmap_id FROM learning_milestones WHERE id = ?",
                (milestone_id,),
            ).fetchone()
            if not row:
                return None
            roadmap_id = int(row["roadmap_id"])
            val = 1 if is_completed else 0
            conn.execute(
                """
                UPDATE learning_milestones
                SET is_completed = ?,
                    completed_at = CASE WHEN ? = 1 THEN CURRENT_TIMESTAMP ELSE NULL END
                WHERE id = ?
                """,
                (val, val, milestone_id),
            )
            stats = conn.execute(
                """
                SELECT COUNT(*) AS total, SUM(is_completed) AS done
                FROM learning_milestones WHERE roadmap_id = ?
                """,
                (roadmap_id,),
            ).fetchone()
            total = int(stats["total"] or 0)
            done = int(stats["done"] or 0)
            pct = round((done / total) * 100.0, 2) if total > 0 else 0.0
            conn.execute(
                "UPDATE learning_roadmaps SET completion_percentage = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                (pct, roadmap_id),
            )
            return pct

    # ------------------------------------------------------------------
    # Feedback History
    # ------------------------------------------------------------------
    def log_feedback(self, student_id: int, action_type: str, action_details: str) -> None:
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO feedback_history (student_id, action_type, action_details) VALUES (?, ?, ?)",
                (student_id, action_type, action_details),
            )

    def get_feedback_history(self, student_id: int, limit: int = 10) -> List[Dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT action_type, action_details, created_at
                FROM feedback_history
                WHERE student_id = ?
                ORDER BY created_at DESC, id DESC
                LIMIT ?
                """,
                (student_id, limit),
            ).fetchall()
            return [dict(r) for r in rows]
