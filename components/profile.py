"""Page 2: Student Profile."""

from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

from agent.agent_controller import AgentController
from components.ui_helpers import apply_plotly_theme, render_hero_banner, render_kpi_card, render_section_header


def render_profile_page(controller: AgentController, student_id_key: str) -> None:
    render_hero_banner(
        f"Profile Configuration • ID: {student_id_key}",
        "Student Profile & Skill Matrix",
        "Maintain your academic background, technical & soft skill proficiencies, and career preferences.",
    )

    loaded = controller.load_student_profile(student_id_key)
    existing = loaded[1] if loaded else None

    if existing:
        avg_tech = (
            round(sum(existing.technical_skills.values()) / len(existing.technical_skills))
            if existing.technical_skills
            else 0
        )
        avg_soft = (
            round(sum(existing.soft_skills.values()) / len(existing.soft_skills))
            if existing.soft_skills
            else 0
        )
        k1, k2, k3 = st.columns(3)
        with k1:
            render_kpi_card(
                "Avg Technical Proficiency",
                f"{avg_tech}/100",
                f"{len(existing.technical_skills)} skills tracked",
                icon="⚙",
                accent_color="#3b82f6",
            )
        with k2:
            render_kpi_card(
                "Avg Soft Skill Score",
                f"{avg_soft}/100",
                f"{len(existing.soft_skills)} soft skills tracked",
                icon="✦",
                accent_color="#10b981",
            )
        with k3:
            render_kpi_card(
                "Selected Interests",
                len(existing.interests),
                existing.preferred_work_type,
                icon="◈",
                accent_color="#06b6d4",
            )

        render_section_header("Current Skill Profile", "Visual breakdown of your saved technical & soft skills")
        vis_col1, vis_col2 = st.columns([1.2, 1])
        with vis_col1:
            if existing.technical_skills:
                sorted_tech = sorted(existing.technical_skills.items(), key=lambda item: item[1])
                tech_fig = go.Figure(
                    go.Bar(
                        x=[v for _, v in sorted_tech],
                        y=[k for k, _ in sorted_tech],
                        orientation="h",
                        marker=dict(
                            color=[v for _, v in sorted_tech],
                            colorscale=[[0, "#1d4ed8"], [0.5, "#3b82f6"], [1, "#06b6d4"]],
                        ),
                        text=[f"{v}" for _, v in sorted_tech],
                        textposition="outside",
                        hovertemplate="<b>%{y}</b><br>Proficiency: %{x}/100<extra></extra>",
                    )
                )
                apply_plotly_theme(tech_fig, height=max(240, 32 * len(sorted_tech) + 60), title="Technical Skills (Sorted)")
                tech_fig.update_layout(xaxis=dict(range=[0, 112], title="Proficiency (0–100)"), yaxis_title="")
                st.plotly_chart(tech_fig, use_container_width=True)
            else:
                st.caption("No technical skills saved yet.")

        with vis_col2:
            if existing.soft_skills:
                s_labels = list(existing.soft_skills.keys())
                s_vals = list(existing.soft_skills.values())
                soft_fig = go.Figure(
                    go.Scatterpolar(
                        r=s_vals + [s_vals[0]],
                        theta=s_labels + [s_labels[0]],
                        fill="toself",
                        fillcolor="rgba(16, 185, 129, 0.22)",
                        line=dict(color="#10b981", width=2),
                        hovertemplate="<b>%{theta}</b>: %{r}/100<extra></extra>",
                    )
                )
                apply_plotly_theme(soft_fig, height=280, title="Soft Skills Radar")
                soft_fig.update_layout(
                    polar=dict(
                        bgcolor="rgba(17,24,39,0.45)",
                        radialaxis=dict(visible=True, range=[0, 100], gridcolor="rgba(148,163,184,0.16)"),
                        angularaxis=dict(gridcolor="rgba(148,163,184,0.16)"),
                    ),
                    showlegend=False,
                )
                st.plotly_chart(soft_fig, use_container_width=True)
            else:
                st.caption("No soft skills saved yet.")

    all_tech_skills = controller.kb.get_all_technical_skills()
    all_soft_skills = ["Communication", "Problem-solving", "Teamwork", "Leadership", "Analytical thinking"]
    all_interests = controller.kb.get_all_interests()

    with st.form("student_profile_form"):
        tab_academic, tab_tech, tab_soft, tab_prefs = st.tabs(
            [
                "1. Personal & Academic",
                "2. Technical Skills",
                "3. Soft Skills",
                "4. Interests & Preferences",
            ]
        )

        with tab_academic:
            col1, col2 = st.columns(2)
            with col1:
                name = st.text_input("Full Name", value=existing.name if existing else "Alex Sharma")
                edu_options = ["High School", "Undergraduate", "Postgraduate", "PhD", "Working Professional"]
                edu_idx = (
                    edu_options.index(existing.education_level)
                    if existing and existing.education_level in edu_options
                    else 1
                )
                education_level = st.selectbox("Education Level", edu_options, index=edu_idx)
                degree = st.text_input("Degree", value=existing.degree if existing else "BTech in AIML")
            with col2:
                specialization = st.text_input(
                    "Specialization",
                    value=existing.specialization if existing else "Artificial Intelligence & Machine Learning",
                )
                academic_interests = st.text_input(
                    "Academic Interests",
                    value=existing.academic_interests if existing else "Machine Learning, Algorithms",
                )
                academic_strengths = st.text_input(
                    "Academic Strengths",
                    value=existing.academic_strengths if existing else "Mathematics, Programming",
                )

            completed_projects = st.text_area(
                "Completed Projects / Experience Summary",
                value=existing.completed_projects if existing else "",
                placeholder="e.g., Built a Python CLI expense tracker and a basic linear regression model.",
            )

        with tab_tech:
            st.caption("Select your technical skills and adjust proficiency sliders (0–100).")
            selected_tech = st.multiselect(
                "Select Technical Skills",
                options=all_tech_skills,
                default=[
                    s
                    for s in (
                        existing.technical_skills.keys()
                        if existing
                        else ["Python", "Java", "SQL", "Mathematics", "Machine Learning"]
                    )
                    if s in all_tech_skills
                ],
            )

            tech_proficiencies = {}
            if selected_tech:
                cols = st.columns(2)
                for idx, skill in enumerate(selected_tech):
                    default_val = existing.technical_skills.get(skill, 50) if existing else 50
                    with cols[idx % 2]:
                        tech_proficiencies[skill] = st.slider(
                            f"{skill}", min_value=0, max_value=100, value=int(default_val), key=f"tech_{skill}"
                        )

            custom_skill = st.text_input("Add Custom Technical Skill (optional, e.g., Rust:60)")
            if custom_skill and ":" in custom_skill:
                c_name, c_val = custom_skill.split(":", 1)
                if c_name.strip():
                    try:
                        tech_proficiencies[c_name.strip()] = max(0, min(100, int(c_val.strip())))
                    except ValueError:
                        pass

        with tab_soft:
            st.caption("Rate your interpersonal and cognitive soft skills (0–100).")
            soft_proficiencies = {}
            scols = st.columns(2)
            for idx, s_skill in enumerate(all_soft_skills):
                default_s = existing.soft_skills.get(s_skill, 70) if existing else 70
                with scols[idx % 2]:
                    soft_proficiencies[s_skill] = st.slider(
                        s_skill, min_value=0, max_value=100, value=int(default_s), key=f"soft_{s_skill}"
                    )

        with tab_prefs:
            interests = st.multiselect(
                "Select Your Interests",
                options=all_interests,
                default=[
                    i
                    for i in (
                        existing.interests
                        if existing
                        else ["Artificial Intelligence", "Software Development", "Data Science"]
                    )
                    if i in all_interests
                ],
            )

            p1, p2, p3 = st.columns(3)
            with p1:
                work_types = [
                    "Development-oriented",
                    "Research-oriented",
                    "Analytics",
                    "Infrastructure",
                    "Creative",
                    "Security Operations",
                ]
                wt_idx = (
                    work_types.index(existing.preferred_work_type)
                    if existing and existing.preferred_work_type in work_types
                    else 0
                )
                preferred_work_type = st.selectbox("Preferred Work Type", work_types, index=wt_idx)
            with p2:
                collab_opts = ["Collaborative", "Individual"]
                c_idx = (
                    collab_opts.index(existing.collaboration_style)
                    if existing and existing.collaboration_style in collab_opts
                    else 0
                )
                collaboration_style = st.selectbox("Collaboration Style", collab_opts, index=c_idx)
            with p3:
                orient_opts = ["Development", "Research"]
                o_idx = (
                    orient_opts.index(existing.work_orientation)
                    if existing and existing.work_orientation in orient_opts
                    else 0
                )
                work_orientation = st.selectbox("Work Orientation", orient_opts, index=o_idx)

        st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)
        submitted = st.form_submit_button("Save Profile & Update Agent", type="primary", use_container_width=True)

    if submitted:
        raw_payload = {
            "student_identifier": student_id_key,
            "name": name,
            "education_level": education_level,
            "degree": degree,
            "specialization": specialization,
            "academic_interests": academic_interests,
            "academic_strengths": academic_strengths,
            "technical_skills": tech_proficiencies,
            "soft_skills": soft_proficiencies,
            "interests": interests,
            "preferred_work_type": preferred_work_type,
            "collaboration_style": collaboration_style,
            "work_orientation": work_orientation,
            "completed_projects": completed_projects,
        }
        controller.save_and_process_profile(raw_payload)
        # Automatically recalculate recommendations if they already exist
        if controller.get_saved_recommendations(student_id_key):
            controller.analyze_career_profile(student_id_key)
        st.success("Profile saved to SQLite! Recommendations have been updated.")
