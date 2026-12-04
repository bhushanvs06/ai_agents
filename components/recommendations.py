"""Page 3: Career Recommendations."""

from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

from agent.agent_controller import AgentController
from components.ui_helpers import (
    apply_plotly_theme,
    esc,
    match_badge_html,
    render_empty_state,
    render_hero_banner,
    render_section_header,
    skill_pills_html,
)

CATEGORY_COLORS = {
    "Excellent Match": "#10b981",
    "Strong Match": "#3b82f6",
    "Moderate Match": "#f59e0b",
    "Low Match": "#f43f5e",
}


def render_recommendations_page(controller: AgentController, student_id_key: str) -> None:
    render_hero_banner(
        "AI Evaluation Engine",
        "Personalized Career Recommendations",
        "Compatibility scores measure alignment with career requirements across skills, interests, academics, and work preferences — not a guarantee of employment.",
    )

    loaded = controller.load_student_profile(student_id_key)
    if not loaded:
        render_empty_state(
            "Student Profile Required",
            "Please create your profile on the Student Profile page first so the agent can evaluate your compatibility.",
        )
        return

    if st.button("Analyse My Career Profile", type="primary", use_container_width=True):
        with st.spinner("Evaluating all careers in knowledge base..."):
            recs = controller.analyze_career_profile(student_id_key, top_n=5)
        st.success("Analysis complete! Top 5 career paths ranked dynamically.")
    else:
        recs = controller.get_saved_recommendations(student_id_key)

    if not recs:
        render_empty_state(
            "Ready to Evaluate Your Profile",
            "Click 'Analyse My Career Profile' above to compute your personalized top 5 career rankings.",
        )
        return

    # Interactive Plotly chart with clean transparent background & threshold lines
    fig = go.Figure(
        go.Bar(
            x=[r["career_name"] for r in recs],
            y=[r["compatibility_score"] for r in recs],
            marker=dict(
                color=[CATEGORY_COLORS.get(r["match_category"], "#3b82f6") for r in recs],
                line=dict(color="rgba(255,255,255,0.12)", width=1),
            ),
            text=[f"{r['compatibility_score']}%" for r in recs],
            textposition="outside",
            customdata=[r["match_category"] for r in recs],
            hovertemplate="<b>%{x}</b><br>Score: %{y}%<br>Category: %{customdata}<extra></extra>",
        )
    )
    apply_plotly_theme(fig, height=350, title="Top 5 Career Compatibility Scores")
    fig.update_layout(yaxis=dict(range=[0, 114], title="Compatibility Score (%)"), xaxis_title="")
    fig.add_hline(
        y=80,
        line_dash="dot",
        line_color="rgba(16, 185, 129, 0.7)",
        annotation_text="80% Excellent",
        annotation_position="top right",
    )
    fig.add_hline(
        y=65,
        line_dash="dot",
        line_color="rgba(59, 130, 246, 0.7)",
        annotation_text="65% Strong",
        annotation_position="top right",
    )
    fig.add_hline(
        y=45,
        line_dash="dot",
        line_color="rgba(245, 158, 11, 0.7)",
        annotation_text="45% Moderate",
        annotation_position="top right",
    )

    # Stacked Horizontal Bar Chart of the 5 weighted factor contributions
    _, profile = loaded
    eval_lookup = {
        ev["career_name"]: ev["weighted_contributions"]
        for ev in controller.decision_engine.evaluate_all_careers(profile, controller.kb.get_all_careers())
    }
    ordered_recs = list(reversed(recs))
    factors = [
        ("technical_skill_match", "Technical (40%)", "#3b82f6"),
        ("interest_match", "Interest (25%)", "#06b6d4"),
        ("soft_skill_match", "Soft Skills (15%)", "#10b981"),
        ("academic_relevance", "Academic (10%)", "#f59e0b"),
        ("career_preference_match", "Preference (10%)", "#8b5cf6"),
    ]
    stack_fig = go.Figure()
    for f_key, f_label, f_color in factors:
        vals = [
            (r.get("weighted_contributions") or eval_lookup.get(r["career_name"], {})).get(f_key, 0.0)
            for r in ordered_recs
        ]
        stack_fig.add_trace(
            go.Bar(
                name=f_label,
                y=[r["career_name"] for r in ordered_recs],
                x=vals,
                orientation="h",
                marker_color=f_color,
                hovertemplate=f"<b>%{{y}}</b><br>{f_label}: %{{x:.1f}} pts<extra></extra>",
            )
        )
    apply_plotly_theme(stack_fig, height=350, title="Weighted Factor Contributions (Top 5)")
    stack_fig.update_layout(
        barmode="stack",
        xaxis=dict(range=[0, 105], title="Weighted Points (Total = Compatibility %)"),
        yaxis_title="",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(size=10)),
    )

    ch1, ch2 = st.columns(2)
    with ch1:
        st.plotly_chart(fig, use_container_width=True)
    with ch2:
        st.plotly_chart(stack_fig, use_container_width=True)

    render_section_header("Detailed Career Match Breakdown", f"Showing top {len(recs)} ranked roles")

    for idx, rec in enumerate(recs, start=1):
        with st.expander(
            f"#{idx} {rec['career_name']} — {rec['compatibility_score']}% ({rec['match_category']})",
            expanded=(idx == 1),
        ):
            badge_html = match_badge_html(rec["match_category"])
            st.markdown(
                f"""
                <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.6rem;">
                    <span style="font-size:1.05rem;font-weight:700;color:#f8fafc;">#{idx} {esc(rec['career_name'])}</span>
                    {badge_html}
                </div>
                <p style="color:#cbd5e1;font-size:0.9rem;margin-bottom:0.75rem;">{esc(rec['description'])}</p>
                """,
                unsafe_allow_html=True,
            )
            st.progress(
                min(1.0, rec["compatibility_score"] / 100.0),
                text=f"Compatibility Score: {rec['compatibility_score']}%",
            )

            c1, c2 = st.columns(2)
            with c1:
                st.markdown("**Matching Skills**")
                if rec["matching_skills"]:
                    match_labels = [
                        f"{m['skill_name']} ({m['current_proficiency']}/{m['required_proficiency']})"
                        for m in rec["matching_skills"]
                    ]
                    st.markdown(skill_pills_html(match_labels, variant="match"), unsafe_allow_html=True)
                else:
                    st.caption("No matching technical skills yet.")

                st.markdown("**Reasons for Recommendation**")
                for reason in rec["reasons"]:
                    st.markdown(f"- {reason}")

            with c2:
                st.markdown("**Missing Skills**")
                if rec["missing_skills"]:
                    st.markdown(skill_pills_html(rec["missing_skills"], variant="missing"), unsafe_allow_html=True)
                else:
                    st.markdown(
                        skill_pills_html(["No completely missing skills"], variant="match"),
                        unsafe_allow_html=True,
                    )

                st.markdown("**Recommended Next Steps**")
                for imp in rec["areas_for_improvement"]:
                    st.markdown(f"- {imp}")

            if st.button(
                f"Select {rec['career_name']} for Skill Gap & Roadmap",
                key=f"sel_{rec['career_name']}",
                type="secondary",
            ):
                st.session_state["selected_career"] = rec["career_name"]
                st.success(
                    f"Selected **{rec['career_name']}**. Open **Skill Gap Analysis** or **Personalized Learning Roadmap** in the sidebar."
                )
