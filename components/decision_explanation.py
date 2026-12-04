"""Page 7: Agent Decision Explanation (BTAM531 Viva View)."""

from __future__ import annotations

import pandas as pd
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


def render_decision_explanation(controller: AgentController, student_id_key: str) -> None:
    render_hero_banner(
        "Explainable AI • BTAM531 Viva View",
        "Agent Decision Explanation",
        "Transparent mathematical breakdown of how CareerPath AI scores, weights, and ranks career paths.",
    )

    loaded = controller.load_student_profile(student_id_key)
    if not loaded:
        render_empty_state(
            "Student Profile Required",
            "Please create your profile on the Student Profile page first to inspect decision explanations.",
        )
        return

    _, profile = loaded
    all_evals = controller.decision_engine.evaluate_all_careers(profile, controller.kb.get_all_careers())

    render_section_header("1. Weighted Compatibility Formula", "Deterministic multi-factor scoring")
    st.markdown(
        """
        <div class="formula-card">
            <div style="font-size:0.82rem;color:#38bdf8;font-weight:700;text-transform:uppercase;letter-spacing:0.06em;margin-bottom:0.4rem;">
                Multi-Criteria Utility Function
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.latex(
        r"\text{Score} = 0.40(\text{Technical}) + 0.25(\text{Interest}) + 0.15(\text{Soft Skills}) + 0.10(\text{Academic}) + 0.10(\text{Preference})"
    )
    st.markdown(
        skill_pills_html(
            [
                "Technical Skills: 40%",
                "Interest Alignment: 25%",
                "Soft Skills: 15%",
                "Academic Relevance: 10%",
                "Work Preference: 10%",
            ],
            variant="neutral",
        ),
        unsafe_allow_html=True,
    )

    render_section_header("2. Full Career Ranking Table", f"All {len(all_evals)} evaluated careers")
    summary_rows = []
    for ev in all_evals:
        cs = ev["component_scores"]
        summary_rows.append(
            {
                "Rank": ev["rank"],
                "Career": ev["career_name"],
                "Total Score (%)": ev["compatibility_score"],
                "Category": ev["match_category"],
                "Technical (40%)": cs["technical_skill_match"],
                "Interest (25%)": cs["interest_match"],
                "Soft Skills (15%)": cs["soft_skill_match"],
                "Academic (10%)": cs["academic_relevance"],
                "Preference (10%)": cs["career_preference_match"],
            }
        )
    st.dataframe(pd.DataFrame(summary_rows), use_container_width=True, hide_index=True)

    # All-Careers Stacked Factor Contribution Chart
    ordered_evals = list(reversed(all_evals))
    all_factors = [
        ("technical_skill_match", "Technical (40%)", "#3b82f6"),
        ("interest_match", "Interest (25%)", "#06b6d4"),
        ("soft_skill_match", "Soft Skills (15%)", "#10b981"),
        ("academic_relevance", "Academic (10%)", "#f59e0b"),
        ("career_preference_match", "Preference (10%)", "#8b5cf6"),
    ]
    all_stack_fig = go.Figure()
    for f_key, f_label, f_color in all_factors:
        all_stack_fig.add_trace(
            go.Bar(
                name=f_label,
                y=[f"#{ev['rank']} {ev['career_name']}" for ev in ordered_evals],
                x=[ev["weighted_contributions"].get(f_key, 0.0) for ev in ordered_evals],
                orientation="h",
                marker_color=f_color,
                hovertemplate=f"<b>%{{y}}</b><br>{f_label}: %{{x:.1f}} pts<extra></extra>",
            )
        )
    apply_plotly_theme(
        all_stack_fig,
        height=max(360, 32 * len(ordered_evals) + 90),
        title=f"All {len(all_evals)} Careers — Weighted Factor Contribution Comparison",
    )
    all_stack_fig.update_layout(
        barmode="stack",
        xaxis=dict(range=[0, 105], title="Total Compatibility Score (Weighted Points)"),
        yaxis_title="",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    st.plotly_chart(all_stack_fig, use_container_width=True)

    render_section_header("3. Detailed Factor Contribution", "Inspect individual career scoring")
    selected_name = st.selectbox("Inspect Career", [e["career_name"] for e in all_evals])
    chosen = next(e for e in all_evals if e["career_name"] == selected_name)

    badge_html = match_badge_html(chosen["match_category"])
    st.markdown(
        f"""
        <div class="surface-card" style="display:flex;justify-content:space-between;align-items:center;">
            <div>
                <span style="font-size:1.1rem;font-weight:700;color:#f8fafc;">Rank #{chosen['rank']} — {esc(chosen['career_name'])}</span>
                <span style="color:#94a3b8;font-size:0.88rem;margin-left:0.65rem;">Total Compatibility: <b>{chosen['compatibility_score']}%</b></span>
            </div>
            {badge_html}
        </div>
        """,
        unsafe_allow_html=True,
    )

    chart_col1, chart_col2 = st.columns([1.2, 1])

    with chart_col1:
        contrib = chosen["weighted_contributions"]
        pretty_labels = [k.replace("_", " ").title() for k in contrib.keys()]
        fig = go.Figure(
            go.Bar(
                x=pretty_labels,
                y=list(contrib.values()),
                marker=dict(
                    color=["#3b82f6", "#06b6d4", "#10b981", "#f59e0b", "#8b5cf6"],
                ),
                text=[f"{v:.1f}" for v in contrib.values()],
                textposition="outside",
                hovertemplate="<b>%{x}</b><br>Weighted Points: %{y:.2f}<extra></extra>",
            )
        )
        apply_plotly_theme(fig, height=340, title=f"Weighted Contributions ({chosen['compatibility_score']} pts)")
        fig.update_layout(yaxis=dict(range=[0, 48], title="Weighted Points"), xaxis_title="")
        st.plotly_chart(fig, use_container_width=True)

    with chart_col2:
        cs = chosen["component_scores"]
        radar_labels = ["Technical", "Interest", "Soft Skills", "Academic", "Preference"]
        radar_vals = [
            cs["technical_skill_match"],
            cs["interest_match"],
            cs["soft_skill_match"],
            cs["academic_relevance"],
            cs["career_preference_match"],
        ]
        radar_fig = go.Figure(
            go.Scatterpolar(
                r=radar_vals + [radar_vals[0]],
                theta=radar_labels + [radar_labels[0]],
                fill="toself",
                fillcolor="rgba(6, 182, 212, 0.22)",
                line=dict(color="#06b6d4", width=2),
                hovertemplate="<b>%{theta}</b>: %{r:.1f}/100<extra></extra>",
            )
        )
        apply_plotly_theme(radar_fig, height=340, title="Raw Component Scores (0–100)")
        radar_fig.update_layout(
            polar=dict(
                bgcolor="rgba(17,24,39,0.45)",
                radialaxis=dict(visible=True, range=[0, 100], gridcolor="rgba(148,163,184,0.16)"),
                angularaxis=dict(gridcolor="rgba(148,163,184,0.16)"),
            ),
            showlegend=False,
        )
        st.plotly_chart(radar_fig, use_container_width=True)

    c1, c2 = st.columns(2)
    with c1:
        reasons_html = "".join(f"<li>{esc(r)}</li>" for r in chosen["reasons"])
        st.markdown(
            f"""
            <div class="surface-card">
                <div style="font-weight:700;color:#f8fafc;margin-bottom:0.5rem;">Why this career received this score</div>
                <ul style="margin:0;padding-left:1.2rem;color:#cbd5e1;font-size:0.88rem;line-height:1.55;">
                    {reasons_html}
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c2:
        if chosen["skill_gaps"]:
            gaps_html = "".join(
                f"<li><b>{esc(g['skill_name'])}</b>: Gap of <code>{g['gap']}</code> ({g['current_proficiency']}/{g['required_proficiency']})</li>"
                for g in chosen["skill_gaps"]
            )
        else:
            gaps_html = "<li style='color:#34d399;'>No technical skill gaps!</li>"
        st.markdown(
            f"""
            <div class="surface-card">
                <div style="font-weight:700;color:#f8fafc;margin-bottom:0.5rem;">Identified Skill Gaps</div>
                <ul style="margin:0;padding-left:1.2rem;color:#cbd5e1;font-size:0.88rem;line-height:1.55;">
                    {gaps_html}
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )
