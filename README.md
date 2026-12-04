# CareerPath AI — Intelligent Career Recommendation Agent

**Course:** BTAM531 — Artificial Intelligence  
**Project Type:** Software-based Intelligent AI Agent (100% Local, No LLMs or External AI APIs)

## 1. Project Introduction
**CareerPath AI** is a goal-based intelligent career recommendation agent built in Python. It evaluates a student's technical skills, soft skills, academic background, interests, and career preferences to dynamically recommend suitable career paths, identify skill gaps, generate dependency-aware learning roadmaps, and adapt recommendations as the student progresses.

## 2. Problem Statement & Objectives
Students often struggle to choose career paths that align with their actual skill proficiencies and interests, or lack a structured plan to bridge their skill gaps.  
**Objectives:**
- Collect and validate student profiles via a dedicated Perception module.
- Represent 12+ technology careers in a structured Knowledge Base.
- Compute explainable compatibility scores using a weighted multi-criteria Decision Engine.
- Identify numerical skill gaps and generate personalized, dependency-ordered learning roadmaps.
- Persist all data in SQLite and adapt recommendations dynamically when profiles or milestones change.

## 3. Intelligent Agent Architecture
- **Perception Module (`agent/perception.py`):** Validates and structures raw student inputs into a `StudentProfile` dataclass.
- **Knowledge Base (`agent/knowledge_base.py` & `data/careers.json`):** Stores structured requirements, tools, projects, and progression paths for 12 careers.
- **Decision-Making Engine (`agent/decision_engine.py`):** Evaluates all careers using the weighted formula:
  $$\text{Score} = 0.40(\text{Technical}) + 0.25(\text{Interest}) + 0.15(\text{Soft Skills}) + 0.10(\text{Academic}) + 0.10(\text{Preference})$$
- **Recommender (`agent/recommender.py`):** Ranks all careers and returns the top 5 with reasons and improvement areas.
- **Skill Gap Analyzer (`agent/skill_gap.py`):** Computes numerical gaps, severity (`Critical`, `High`, `Moderate`, `Low`), and priority learning order.
- **Roadmap Generator (`agent/roadmap.py`):** Builds dynamic learning phases ordered by foundational dependencies.
- **Feedback Manager (`agent/feedback.py`):** Logs skill updates and milestone completions, triggering recommendation recalculation.
- **Agent Controller (`agent/agent_controller.py`):** Central coordinator independent of the Streamlit UI.

## 4. AI Techniques Demonstrated
- Goal-Based Intelligent Agent Architecture
- Perception & Environment Interaction
- Structured Knowledge Representation (JSON + SQLite)
- Rule-Based Reasoning & Weighted Multi-Criteria Decision-Making
- Dynamic Search & Ranking
- Goal-Oriented Planning (Dependency-Aware Roadmap Generation)
- Feedback-Driven Adaptation

## 5. Technology Stack
- **Language:** Python 3.11+
- **Frontend:** Streamlit
- **Database:** SQLite3
- **Data & Visualization:** Pandas, Plotly
- **Testing:** Pytest

## 6. Installation & Execution
```bash
cd Career-Recommendation-Agent
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

### Running Tests
```bash
.venv/bin/pytest -v
```

## 7. Disclaimer
Compatibility scores represent alignment between a student's current profile and career requirements. They are not predictions or guarantees of employment success.
