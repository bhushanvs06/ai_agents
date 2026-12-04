# Academic Project Report Material — BTAM531 (Artificial Intelligence)

## Title
**Design and Development of an Intelligent Career Recommendation Agent (CareerPath AI)**

## Abstract
This project presents **CareerPath AI**, an autonomous, goal-based Intelligent Career Recommendation Agent implemented in Python using traditional Artificial Intelligence techniques without external LLMs or cloud APIs. The system perceives student profiles, represents domain knowledge in a structured knowledge base, evaluates career compatibility using a weighted multi-criteria decision engine, performs numerical skill gap analysis, generates dependency-ordered learning roadmaps, and adapts recommendations through feedback-driven updates persisted in SQLite.

## 1. Introduction & Problem Definition
Selecting a career in computing and AI requires balancing technical proficiencies, personal interests, soft skills, and academic background. Static career quizzes fail to quantify skill gaps or adapt to a student's learning progress. CareerPath AI addresses this by modeling career guidance as a goal-based intelligent agent problem.

## 2. System Architecture
The agent follows a modular architecture:
1. **Perception (`agent/perception.py`):** Sanitizes and normalizes student inputs.
2. **Knowledge Base (`agent/knowledge_base.py`):** Encodes 12 careers with required proficiencies (0–100), soft skills, interests, tools, and progression paths.
3. **Decision Engine (`agent/decision_engine.py`):** Computes normalized component scores (0–100) and applies weights: Technical (40%), Interest (25%), Soft Skills (15%), Academic Relevance (10%), Career Preference (10%).
4. **Skill Gap & Roadmap (`agent/skill_gap.py`, `agent/roadmap.py`):** Quantifies gaps and plans learning phases respecting prerequisite dependencies.
5. **Feedback & Persistence (`agent/feedback.py`, `database/db.py`):** Stores profiles, recommendations, roadmaps, and milestone progress in SQLite.

## 3. Methodology
- **Proficiency-Based Matching:** Each required skill is evaluated as $\min(1.0, \text{student\_proficiency} / \text{required\_proficiency}) \times 100$.
- **Decision Categories:** Excellent Match (80–100), Strong Match (65–79), Moderate Match (45–64), Low Match (<45).
- **Explainability:** Every recommendation outputs component scores, weighted contributions, matching skills, missing skills, and human-readable reasons.

## 4. Results & Verification
All 6 automated unit and end-to-end tests in `tests/` pass, verifying:
- Mathematical correctness of weighted compatibility scoring.
- Graceful handling of empty and invalid inputs.
- Accurate skill gap calculation and exclusion of already-mastered skills.
- Dependency-ordered roadmap generation.
- Feedback-driven adaptation and SQLite persistence across restarts.

## 5. Conclusion & Future Scope
CareerPath AI demonstrates core AI principles—perception, knowledge representation, weighted decision-making, planning, and adaptation—in a fully local, explainable application. Future enhancements include collaborative filtering across anonymized student cohorts and local resume parsing.
