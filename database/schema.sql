-- SQLite Schema for Intelligent Career Recommendation Agent (CareerPath AI)

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS student_profiles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_identifier TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    education_level TEXT NOT NULL DEFAULT 'Undergraduate',
    degree TEXT NOT NULL DEFAULT '',
    specialization TEXT NOT NULL DEFAULT '',
    academic_interests TEXT NOT NULL DEFAULT '',
    academic_strengths TEXT NOT NULL DEFAULT '',
    preferred_work_type TEXT NOT NULL DEFAULT 'Development-oriented',
    preferred_domains TEXT NOT NULL DEFAULT '',
    collaboration_style TEXT NOT NULL DEFAULT 'Collaborative',
    work_orientation TEXT NOT NULL DEFAULT 'Development',
    completed_projects TEXT NOT NULL DEFAULT '',
    experience_summary TEXT NOT NULL DEFAULT '',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS student_skills (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    skill_name TEXT NOT NULL,
    skill_category TEXT NOT NULL DEFAULT 'Technical',
    proficiency INTEGER NOT NULL CHECK (proficiency >= 0 AND proficiency <= 100),
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES student_profiles(id) ON DELETE CASCADE,
    UNIQUE (student_id, skill_name)
);

CREATE TABLE IF NOT EXISTS student_interests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    interest_name TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES student_profiles(id) ON DELETE CASCADE,
    UNIQUE (student_id, interest_name)
);

CREATE TABLE IF NOT EXISTS career_knowledge_base (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    career_name TEXT NOT NULL UNIQUE,
    domain TEXT NOT NULL,
    skill_level TEXT NOT NULL DEFAULT 'Intermediate',
    description TEXT NOT NULL,
    career_json TEXT NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS career_recommendations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    career_name TEXT NOT NULL,
    compatibility_score REAL NOT NULL,
    technical_score REAL NOT NULL,
    interest_score REAL NOT NULL,
    soft_skill_score REAL NOT NULL,
    academic_score REAL NOT NULL,
    preference_score REAL NOT NULL,
    match_category TEXT NOT NULL,
    rank_position INTEGER NOT NULL,
    explanation_json TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES student_profiles(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS skill_gap_analysis (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    career_name TEXT NOT NULL,
    skill_name TEXT NOT NULL,
    current_proficiency INTEGER NOT NULL,
    required_proficiency INTEGER NOT NULL,
    gap_value INTEGER NOT NULL,
    severity TEXT NOT NULL,
    priority_order INTEGER NOT NULL,
    analyzed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES student_profiles(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS learning_roadmaps (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    career_name TEXT NOT NULL,
    total_phases INTEGER NOT NULL DEFAULT 0,
    completion_percentage REAL NOT NULL DEFAULT 0.0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES student_profiles(id) ON DELETE CASCADE,
    UNIQUE (student_id, career_name)
);

CREATE TABLE IF NOT EXISTS learning_milestones (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    roadmap_id INTEGER NOT NULL,
    phase_number INTEGER NOT NULL,
    phase_title TEXT NOT NULL,
    skill_name TEXT NOT NULL,
    duration TEXT NOT NULL,
    practice_activities TEXT NOT NULL,
    mini_project TEXT NOT NULL,
    completion_criteria TEXT NOT NULL,
    is_completed INTEGER NOT NULL DEFAULT 0,
    completed_at TIMESTAMP NULL,
    FOREIGN KEY (roadmap_id) REFERENCES learning_roadmaps(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS feedback_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    action_type TEXT NOT NULL,
    action_details TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES student_profiles(id) ON DELETE CASCADE
);
