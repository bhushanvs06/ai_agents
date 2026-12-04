"""Page 6: Personalized Learning Roadmap."""

from __future__ import annotations

import re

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


def render_roadmap_page(controller: AgentController, student_id_key: str) -> None:
    render_hero_banner(
        "Adaptive Learning Planner",
        "Personalized Learning Roadmap",
        "Dynamic, dependency-ordered learning phases tailored to close your skill gaps.",
    )

    loaded = controller.load_student_profile(student_id_key)
    if not loaded:
        render_empty_state(
            "Student Profile Required",
            "Please create your profile on the Student Profile page first to generate a personalized roadmap.",
        )
        return

    career_names = controller.kb.get_career_names()
    default_career = st.session_state.get("selected_career", career_names[0])
    idx = career_names.index(default_career) if default_career in career_names else 0

    col_sel, col_btn = st.columns([2.2, 1])
    with col_sel:
        selected_career = st.selectbox("Target Career Goal", career_names, index=idx)
    st.session_state["selected_career"] = selected_career

    with col_btn:
        st.markdown("<div style='height:1.72rem'></div>", unsafe_allow_html=True)
        refresh_clicked = st.button("Generate / Refresh Roadmap", type="primary", use_container_width=True)

    if refresh_clicked:
        roadmap = controller.generate_roadmap(selected_career, student_id_key)
    else:
        student_db_id, _ = loaded
        roadmap = controller.db.get_roadmap(student_db_id, selected_career)
        if not roadmap:
            roadmap = controller.generate_roadmap(selected_career, student_id_key)

    if not roadmap:
        render_empty_state(
            "No Roadmap Generated Yet",
            "Click 'Generate / Refresh Roadmap' above to build your personalized learning plan.",
        )
        return

    milestones = roadmap["milestones"]
    total_phases = len(milestones)
    completed_phases = sum(1 for m in milestones if m["is_completed"])
    pct = roadmap["completion_percentage"]

    k1, k2, k3 = st.columns(3)
    with k1:
        render_kpi_card(
            "Overall Completion",
            f"{pct}%",
            "Synced to SQLite",
            icon="◎",
            accent_color="#10b981",
        )
    with k2:
        render_kpi_card(
            "Phases Completed",
            f"{completed_phases} / {total_phases}",
            "Check off milestones below",
            icon="✓",
            accent_color="#3b82f6",
        )
    with k3:
        render_kpi_card(
            "Target Career",
            selected_career,
            "Dependency-ordered path",
            icon="★",
            accent_color="#06b6d4",
        )

    st.progress(min(1.0, pct / 100.0), text=f"Roadmap Progress: {pct}%")

    if milestones:
        pending_phases = total_phases - completed_phases
        gauge_fig = go.Figure(
            go.Pie(
                labels=["Completed", "Pending"],
                values=[completed_phases, pending_phases],
                hole=0.62,
                marker=dict(colors=["#10b981", "#1e293b"]),
                textinfo="label+value",
                hovertemplate="<b>%{label}</b><br>Phases: %{value} (%{percent})<extra></extra>",
            )
        )
        apply_plotly_theme(gauge_fig, height=280, title="Roadmap Completion")
        gauge_fig.update_layout(
            showlegend=True,
            legend=dict(orientation="h", y=-0.12, x=0.5, xanchor="center"),
            annotations=[
                dict(
                    text=f"<b>{pct:.0f}%</b>",
                    x=0.5,
                    y=0.5,
                    font_size=22,
                    font_color="#f8fafc",
                    showarrow=False,
                )
            ],
        )

        # Gantt-style Phase Timeline Chart (duration in weeks)
        starts: list[int] = []
        durations: list[int] = []
        phase_labels: list[str] = []
        bar_colors: list[str] = []
        status_texts: list[str] = []
        cursor = 0
        for m in milestones:
            match_num = re.search(r"\d+", str(m.get("duration", "2 weeks")))
            dur = int(match_num.group()) if match_num else 2
            starts.append(cursor)
            durations.append(dur)
            phase_labels.append(f"P{m['phase_number']}: {m['skill_name']}")
            done = bool(m["is_completed"])
            bar_colors.append("#10b981" if done else "#3b82f6")
            status_texts.append(f"{dur}w ({'Completed' if done else 'Pending'})")
            cursor += dur

        timeline_fig = go.Figure(
            go.Bar(
                base=list(reversed(starts)),
                x=list(reversed(durations)),
                y=list(reversed(phase_labels)),
                orientation="h",
                marker_color=list(reversed(bar_colors)),
                text=list(reversed(status_texts)),
                textposition="auto",
                hovertemplate="<b>%{y}</b><br>Duration: %{x} week(s)<extra></extra>",
            )
        )
        apply_plotly_theme(
            timeline_fig,
            height=max(280, 38 * len(milestones) + 80),
            title="Phase Timeline (Weeks)",
        )
        timeline_fig.update_layout(
            xaxis=dict(range=[0, max(cursor + 1, 2)], title="Cumulative Weeks"),
            yaxis_title="",
            showlegend=False,
        )

        r_col1, r_col2 = st.columns([1, 1.5])
        with r_col1:
            st.plotly_chart(gauge_fig, use_container_width=True)
        with r_col2:
            st.plotly_chart(timeline_fig, use_container_width=True)

    render_section_header("Learning Phases & Milestones", "Mark phases complete to adapt your progress")

    for m in milestones:
        is_done = bool(m["is_completed"])
        col_chk, col_body = st.columns([0.07, 0.93])
        with col_chk:
            st.markdown("<div style='height:0.85rem'></div>", unsafe_allow_html=True)
            checked = st.checkbox(
                "Done",
                value=is_done,
                key=f"ms_{m['id']}",
                label_visibility="collapsed",
            )
            if checked != is_done:
                controller.toggle_milestone(m["id"], m["phase_title"], checked, student_id_key)
                st.rerun()

        with col_body:
            card_cls = "phase-card phase-card-done" if is_done else "phase-card"
            status_badge = (
                '<span class="badge-excellent">Completed</span>'
                if is_done
                else '<span class="badge-strong">In Progress</span>'
            )
            st.markdown(
                f"""
                <div class="{card_cls}">
                    <div class="phase-header">
                        <div class="phase-title">Phase {esc(m['phase_number'])}: {esc(m['phase_title'])}</div>
                        <div class="phase-meta">
                            <span class="skill-pill skill-pill-neutral">{esc(m['skill_name'])}</span>
                            <span class="skill-pill skill-pill-amber">{esc(m['duration'])}</span>
                            {status_badge}
                        </div>
                    </div>
                    <div style="font-size:0.88rem;color:#cbd5e1;margin-bottom:0.45rem;">
                        <b>Practice Activities:</b> {esc(m['practice_activities'])}
                    </div>
                    <div class="mini-project-box">
                        <b>Mini-Project:</b> {esc(m['mini_project'])}
                    </div>
                    <div style="font-size:0.84rem;color:#94a3b8;margin-top:0.35rem;">
                        <b>Completion Criteria:</b> {esc(m['completion_criteria'])}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
