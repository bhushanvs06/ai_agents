"""Page 5: Skill Gap Analysis."""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from agent.agent_controller import AgentController
from components.ui_helpers import (
    apply_plotly_theme,
    esc,
    render_empty_state,
    render_hero_banner,
    render_kpi_card,
    render_section_header,
)


def render_skill_gap_page(controller: AgentController, student_id_key: str) -> None:
    render_hero_banner(
        "Diagnostic Engine",
        "Skill Gap Analysis",
        "Compare your current technical proficiency against target career benchmarks and prioritize what to learn next.",
    )

    loaded = controller.load_student_profile(student_id_key)
    if not loaded:
        render_empty_state(
            "Student Profile Required",
            "Please create your profile on the Student Profile page first to run a skill gap diagnostic.",
        )
        return

    career_names = controller.kb.get_career_names()
    default_career = st.session_state.get("selected_career", career_names[0])
    idx = career_names.index(default_career) if default_career in career_names else 0
    selected_career = st.selectbox("Select Target Career", career_names, index=idx)
    st.session_state["selected_career"] = selected_career

    gap_data = controller.analyze_skill_gaps(selected_career, student_id_key)
    if not gap_data:
        st.error("Unable to analyze skill gaps.")
        return

    skills = gap_data["all_skills"]
    df = pd.DataFrame(skills)

    # Summary KPI Row
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_card(
            "Met Skills",
            len(gap_data["met_skills"]),
            "At or above target",
            icon="✓",
            accent_color="#10b981",
        )
    with k2:
        render_kpi_card(
            "Needs Improvement",
            len(gap_data["needs_improvement"]),
            "Partial proficiency",
            icon="▲",
            accent_color="#f59e0b",
        )
    with k3:
        render_kpi_card(
            "Missing Skills",
            len(gap_data["missing_skills"]),
            "Zero current score",
            icon="✕",
            accent_color="#f43f5e",
        )
    with k4:
        render_kpi_card(
            "Total Actionable Gaps",
            gap_data["total_gaps"],
            f"Target: {selected_career}",
            icon="◈",
            accent_color="#3b82f6",
        )

    # Grouped bar chart: Current vs Required
    fig = go.Figure(
        data=[
            go.Bar(
                name="Current Proficiency",
                x=df["skill_name"],
                y=df["current_proficiency"],
                marker_color="#3b82f6",
                hovertemplate="<b>%{x}</b><br>Current: %{y}/100<extra></extra>",
            ),
            go.Bar(
                name="Required Proficiency",
                x=df["skill_name"],
                y=df["required_proficiency"],
                marker_color="#334155",
                hovertemplate="<b>%{x}</b><br>Required: %{y}/100<extra></extra>",
            ),
        ]
    )
    apply_plotly_theme(fig, height=370, title=f"Skill Comparison for {selected_career}")
    fig.update_layout(
        barmode="group",
        yaxis=dict(range=[0, 108], title="Proficiency (0–100)"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    fig.add_hline(
        y=70,
        line_dash="dot",
        line_color="rgba(6, 182, 212, 0.55)",
        annotation_text="Core Competency Benchmark (70)",
        annotation_position="top right",
    )
    st.plotly_chart(fig, use_container_width=True)

    # Gap Magnitude & Severity Horizontal Bar Chart + Readiness Donut Chart
    sev_colors = {
        "Critical": "#f43f5e",
        "High": "#fb7185",
        "Moderate": "#f59e0b",
        "Low": "#3b82f6",
        "None": "#10b981",
    }
    gap_df = df.sort_values(by=["gap", "required_proficiency"], ascending=[True, True])
    gap_bar_fig = go.Figure(
        go.Bar(
            x=gap_df["gap"],
            y=gap_df["skill_name"],
            orientation="h",
            marker=dict(color=[sev_colors.get(s, "#3b82f6") for s in gap_df["severity"]]),
            text=[f"{g} ({sev})" if g > 0 else "Met" for g, sev in zip(gap_df["gap"], gap_df["severity"])],
            textposition="outside",
            hovertemplate="<b>%{y}</b><br>Gap: %{x} pts<extra></extra>",
        )
    )
    apply_plotly_theme(gap_bar_fig, height=max(260, 34 * len(gap_df) + 70), title="Gap Magnitude & Severity")
    max_gap = max(int(gap_df["gap"].max()), 10) if not gap_df.empty else 10
    gap_bar_fig.update_layout(xaxis=dict(range=[0, max_gap + 22], title="Gap Points"), yaxis_title="")

    donut_labels = ["Met", "Needs Improvement", "Missing"]
    donut_values = [
        len(gap_data["met_skills"]),
        len(gap_data["needs_improvement"]),
        len(gap_data["missing_skills"]),
    ]
    donut_fig = go.Figure(
        go.Pie(
            labels=donut_labels,
            values=donut_values,
            hole=0.55,
            marker=dict(colors=["#10b981", "#f59e0b", "#f43f5e"]),
            textinfo="label+value",
            hovertemplate="<b>%{label}</b><br>Skills: %{value} (%{percent})<extra></extra>",
        )
    )
    apply_plotly_theme(donut_fig, height=300, title="Skill Readiness Breakdown")
    donut_fig.update_layout(showlegend=True, legend=dict(orientation="h", y=-0.12, x=0.5, xanchor="center"))

    gcol1, gcol2 = st.columns([1.25, 1])
    with gcol1:
        st.plotly_chart(gap_bar_fig, use_container_width=True)
    with gcol2:
        st.plotly_chart(donut_fig, use_container_width=True)

    col_table, col_priority = st.columns([1.35, 1])

    with col_table:
        render_section_header("Detailed Skill Gap Breakdown", "All required technical skills")
        st.dataframe(
            df[["skill_name", "current_proficiency", "required_proficiency", "gap", "status", "severity"]],
            use_container_width=True,
            hide_index=True,
        )

    with col_priority:
        render_section_header("Priority Action List", "Ordered by largest gap")
        if gap_data["recommended_learning_order"]:
            gap_lookup = {s["skill_name"]: s for s in skills}
            for i, skill_name in enumerate(gap_data["recommended_learning_order"], start=1):
                info = gap_lookup.get(skill_name, {})
                sev = info.get("severity", "Moderate")
                gap_val = info.get("gap", 0)
                badge_cls = (
                    "badge-low"
                    if sev in ("Critical", "High")
                    else "badge-moderate"
                    if sev == "Moderate"
                    else "badge-strong"
                )
                st.markdown(
                    f"""
                    <div class="priority-row">
                        <div>
                            <span style="color:#64748b;font-weight:700;margin-right:0.45rem;">#{i}</span>
                            <span style="font-weight:600;color:#f8fafc;">{esc(skill_name)}</span>
                        </div>
                        <div style="display:flex;align-items:center;gap:0.5rem;">
                            <span style="font-size:0.78rem;color:#94a3b8;">Gap: {gap_val}</span>
                            <span class="{badge_cls}">{esc(sev)}</span>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        else:
            st.success("You meet all technical skill requirements for this career!")
