"""CareerPath AI — Intelligent Career Recommendation Agent (BTAM531)."""

from __future__ import annotations

from pathlib import Path
import streamlit as st

from agent.agent_controller import AgentController
from components.career_explorer import render_career_explorer
from components.dashboard import render_dashboard
from components.decision_explanation import render_decision_explanation
from components.profile import render_profile_page
from components.recommendations import render_recommendations_page
from components.roadmap_view import render_roadmap_page
from components.skill_gap_view import render_skill_gap_page
from components.ui_helpers import esc

st.set_page_config(
    page_title="CareerPath AI",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Load custom dark theme CSS
css_path = Path(__file__).resolve().parent / "assets" / "style.css"
if css_path.exists():
    st.markdown(f"<style>{css_path.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)


@st.cache_resource
def get_controller() -> AgentController:
    return AgentController()


def main() -> None:
    controller = get_controller()

    with st.sidebar:
        st.markdown(
            """
            <div class="sidebar-brand">
                <div class="sidebar-brand-title">🧭 CareerPath AI</div>
                <div class="sidebar-brand-sub">Intelligent Career Recommendation Agent</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        student_id_key = (
            st.text_input(
                "Active Student ID",
                value=st.session_state.get("student_id_key", "default_student"),
                help="Switch or create profiles by changing the Student ID.",
            ).strip()
            or "default_student"
        )
        st.session_state["student_id_key"] = student_id_key

        loaded_profile = controller.load_student_profile(student_id_key)
        if loaded_profile:
            _, profile_obj = loaded_profile
            st.markdown(
                f"""
                <div class="status-pill status-pill-active">
                    ● Profile Loaded · {esc(profile_obj.name)}
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                """
                <div class="status-pill status-pill-pending">
                    ○ Profile Not Created Yet
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.divider()

        page = st.radio(
            "Workspace Navigation",
            [
                "Dashboard",
                "Student Profile",
                "Career Recommendations",
                "Career Explorer",
                "Skill Gap Analysis",
                "Personalized Learning Roadmap",
                "Agent Decision Explanation",
            ],
        )

        st.divider()
        st.caption("Course: BTAM531 — Artificial Intelligence")
        st.caption("100% Local • Rule & Weighted-Scoring AI")

    if page == "Dashboard":
        render_dashboard(controller, student_id_key)
    elif page == "Student Profile":
        render_profile_page(controller, student_id_key)
    elif page == "Career Recommendations":
        render_recommendations_page(controller, student_id_key)
    elif page == "Career Explorer":
        render_career_explorer(controller)
    elif page == "Skill Gap Analysis":
        render_skill_gap_page(controller, student_id_key)
    elif page == "Personalized Learning Roadmap":
        render_roadmap_page(controller, student_id_key)
    elif page == "Agent Decision Explanation":
        render_decision_explanation(controller, student_id_key)


if __name__ == "__main__":
    main()
