"""Page 1: Dashboard."""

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
    render_kpi_card,
    render_section_header,
    skill_pills_html,
)


def render_dashboard(controller: AgentController, student_id_key: str) -> None:
    loaded = controller.load_student_profile(student_id_key)
    if not loaded:
        render_hero_banner(
            "BTAM531 • Intelligent Career Agent",
            "Welcome to CareerPath AI",
            "Goal-based career recommendation, skill-gap diagnostics, and personalized learning roadmaps.",
        )
        render_empty_state(
            "No Student Profile Found Yet",
            "Select 'Student Profile' in the sidebar to enter your academic background, technical & soft skills, and career interests. Once saved, CareerPath AI will evaluate your profile against all careers in the knowledge base.",
        )
        return

    student_db_id, profile = loaded
    recs = controller.get_saved_recommendations(student_id_key)
    top_rec = recs[0] if recs else None

    gap_count = 0
    if top_rec:
        gap_data = controller.analyze_skill_gaps(top_rec["career_name"], student_id_key)
        gap_count = gap_data["total_gaps"] if gap_data else 0

    roadmaps = controller.db.get_all_roadmaps(student_db_id)
    roadmap_pct = roadmaps[0]["completion_percentage"] if roadmaps else 0.0

    edu_summary = f"{profile.education_level} • {profile.degree or 'N/A'} ({profile.specialization or 'General'})"
    render_hero_banner(
        f"Student Workspace • ID: {student_id_key}",
        f"Welcome back, {profile.name}",
        edu_summary,
    )

    # 4 Custom HTML KPI Cards
    total_skills = len(profile.technical_skills) + len(profile.soft_skills)
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_kpi_card(
            "Registered Skills",
            total_skills,
            f"{len(profile.technical_skills)} technical · {len(profile.soft_skills)} soft",
            icon="◈",
            accent_color="#3b82f6",
        )
    with c2:
        render_kpi_card(
            "Top Career Match",
            top_rec["career_name"] if top_rec else "Not Analysed",
            top_rec["match_category"] if top_rec else "Run analysis to rank",
            icon="★",
            accent_color="#06b6d4",
        )
    with c3:
        score_val = f"{top_rec['compatibility_score']}%" if top_rec else "—"
        render_kpi_card(
            "Compatibility Score",
            score_val,
            "Weighted multi-factor score" if top_rec else "Awaiting evaluation",
            icon="◎",
            accent_color="#10b981",
        )
    with c4:
        render_kpi_card(
            "Skill Gaps (Top Role)",
            gap_count if top_rec else "—",
            "Actionable skills to build" if top_rec else "Select a target role",
            icon="△",
            accent_color="#f59e0b",
        )

    st.progress(min(1.0, roadmap_pct / 100.0), text=f"Latest Learning Roadmap Completion: {roadmap_pct}%")

    col_left, col_right = st.columns([1.25, 1])

    with col_left:
        render_section_header("Career Compatibility Rankings", "Top evaluated career paths")
        if recs:
            sorted_recs = sorted(recs, key=lambda r: r["compatibility_score"])
            fig = go.Figure(
                go.Bar(
                    x=[r["compatibility_score"] for r in sorted_recs],
                    y=[r["career_name"] for r in sorted_recs],
                    orientation="h",
                    marker=dict(
                        color=[r["compatibility_score"] for r in sorted_recs],
                        colorscale=[[0, "#1d4ed8"], [0.5, "#3b82f6"], [1, "#06b6d4"]],
                    ),
                    text=[f"{r['compatibility_score']}%" for r in sorted_recs],
                    textposition="outside",
                    hovertemplate="<b>%{y}</b><br>Compatibility: %{x}%<extra></extra>",
                )
            )
            apply_plotly_theme(fig, height=300)
            fig.update_layout(xaxis=dict(range=[0, 112], title="Compatibility Score (%)"), yaxis_title="")
            st.plotly_chart(fig, use_container_width=True)
        else:
            render_empty_state(
                "No Career Rankings Yet",
                "Open 'Career Recommendations' in the sidebar and click 'Analyse My Career Profile' to compute your personalized rankings.",
            )

        render_section_header("Student Profile Snapshot", "Academic & work preferences")
        interests_html = (
            skill_pills_html(profile.interests, variant="neutral")
            if profile.interests
            else '<span style="color:#64748b;font-size:0.85rem;">No interests selected</span>'
        )
        badge_html = match_badge_html(top_rec["match_category"]) if top_rec else ""
        st.markdown(
            f"""
            <div class="surface-card">
                <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.6rem;">
                    <span style="font-weight:700;font-size:1rem;color:#f8fafc;">{esc(profile.name)}</span>
                    {badge_html}
                </div>
                <div style="font-size:0.86rem;color:#cbd5e1;margin-bottom:0.45rem;">
                    <b>Work Style:</b> {esc(profile.preferred_work_type)} &nbsp;|&nbsp; {esc(profile.collaboration_style)} &nbsp;|&nbsp; {esc(profile.work_orientation)}
                </div>
                <div style="font-size:0.82rem;color:#94a3b8;margin-bottom:0.25rem;"><b>Interests:</b></div>
                {interests_html}
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col_right:
        render_section_header("Skill Proficiency Radar", "Top registered skills")
        combined_skills = list(profile.technical_skills.items())[:6]
        if combined_skills:
            labels = [k for k, _ in combined_skills]
            values = [v for _, v in combined_skills]
            radar_fig = go.Figure(
                go.Scatterpolar(
                    r=values + [values[0]],
                    theta=labels + [labels[0]],
                    fill="toself",
                    fillcolor="rgba(59, 130, 246, 0.22)",
                    line=dict(color="#3b82f6", width=2),
                    hovertemplate="<b>%{theta}</b>: %{r}/100<extra></extra>",
                )
            )
            apply_plotly_theme(radar_fig, height=280)
            radar_fig.update_layout(
                polar=dict(
                    bgcolor="rgba(17,24,39,0.45)",
                    radialaxis=dict(visible=True, range=[0, 100], gridcolor="rgba(148,163,184,0.16)"),
                    angularaxis=dict(gridcolor="rgba(148,163,184,0.16)"),
                ),
                showlegend=False,
            )
            st.plotly_chart(radar_fig, use_container_width=True)
        else:
            st.caption("Add technical skills in Student Profile to view your skill radar.")

        render_section_header("Skill Category Breakdown", "Technical vs Soft skills average & count")
        tech_vals = list(profile.technical_skills.values())
        soft_vals = list(profile.soft_skills.values())
        tech_avg = round(sum(tech_vals) / len(tech_vals), 1) if tech_vals else 0.0
        soft_avg = round(sum(soft_vals) / len(soft_vals), 1) if soft_vals else 0.0
        if tech_vals or soft_vals:
            cat_fig = go.Figure(
                data=[
                    go.Bar(
                        name="Avg Proficiency",
                        x=["Technical Skills", "Soft Skills"],
                        y=[tech_avg, soft_avg],
                        marker_color=["#3b82f6", "#10b981"],
                        text=[f"{tech_avg}/100 ({len(tech_vals)} skills)", f"{soft_avg}/100 ({len(soft_vals)} skills)"],
                        textposition="outside",
                        hovertemplate="<b>%{x}</b><br>Avg Proficiency: %{y}/100<extra></extra>",
                    )
                ]
            )
            apply_plotly_theme(cat_fig, height=240)
            cat_fig.update_layout(
                yaxis=dict(range=[0, 118], title="Avg Score (0–100)"),
                xaxis_title="",
                showlegend=False,
            )
            st.plotly_chart(cat_fig, use_container_width=True)
        else:
            st.caption("No technical or soft skills registered yet.")

        render_section_header("Recent Activity Timeline", "Profile & adaptation log")
        history = controller.feedback_manager.get_recent_feedback(student_db_id, limit=6)
        if history:
            timeline_html = "".join(
                f'<div class="timeline-item">'
                f'<div class="timeline-badge">{esc(item["action_type"])}</div>'
                f'<div class="timeline-text">{esc(item["action_details"])}</div>'
                f'<div class="timeline-time">{esc(item["created_at"])}</div>'
                f"</div>"
                for item in history
            )
            st.markdown(f'<div class="surface-card">{timeline_html}</div>', unsafe_allow_html=True)
        else:
            st.caption("No recent updates recorded.")
