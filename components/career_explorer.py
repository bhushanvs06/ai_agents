"""Page 4: Career Explorer."""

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
    render_section_header,
    skill_pills_html,
)


def render_career_explorer(controller: AgentController) -> None:
    render_hero_banner(
        "Knowledge Base Browser",
        "Career Explorer",
        "Browse all career paths in the knowledge base, filter by domain or skills, and compare roles side by side.",
    )

    kb = controller.kb
    all_careers = kb.get_all_careers()
    if all_careers:
        domain_counts: dict[str, int] = {}
        for c_item in all_careers:
            d_name = c_item.get("domain", "General")
            domain_counts[d_name] = domain_counts.get(d_name, 0) + 1
        kb_fig = go.Figure(
            go.Pie(
                labels=list(domain_counts.keys()),
                values=list(domain_counts.values()),
                hole=0.52,
                marker=dict(colors=["#3b82f6", "#06b6d4", "#10b981", "#f59e0b", "#8b5cf6", "#f43f5e"]),
                textinfo="label+value",
                hovertemplate="<b>%{label}</b><br>Careers: %{value} (%{percent})<extra></extra>",
            )
        )
        apply_plotly_theme(kb_fig, height=280, title="Knowledge Base Overview — Careers by Domain")
        kb_fig.update_layout(showlegend=True, legend=dict(orientation="v", x=1.02, y=0.5))
        st.plotly_chart(kb_fig, use_container_width=True)

    c1, c2, c3, c4 = st.columns(4)
    domain = c1.selectbox("Domain", ["All"] + kb.get_domains())
    skill_level = c2.selectbox("Skill Level", ["All", "Beginner", "Intermediate", "Advanced"])
    req_skill = c3.selectbox("Required Skill", ["All"] + kb.get_all_technical_skills())
    interest = c4.selectbox("Interest", ["All"] + kb.get_all_interests())

    filtered = kb.filter_careers(
        domain=domain, skill_level=skill_level, required_skill=req_skill, interest=interest
    )

    render_section_header("Matching Career Paths", f"Showing {len(filtered)} career(s)")

    if not filtered:
        render_empty_state(
            "No Careers Match Selected Filters",
            "Try resetting one or more filter dropdowns above to view available career paths.",
        )
    else:
        for career in filtered:
            with st.expander(f"{career['career_name']} ({career['domain']} — {career['skill_level']})"):
                st.markdown(
                    f"""
                    <div style="display:flex;flex-wrap:wrap;gap:0.5rem;margin-bottom:0.65rem;">
                        <span class="skill-pill skill-pill-neutral">Domain: {esc(career['domain'])}</span>
                        <span class="skill-pill skill-pill-amber">Level: {esc(career['skill_level'])}</span>
                    </div>
                    <p style="color:#cbd5e1;font-size:0.9rem;margin-bottom:0.75rem;">{esc(career['description'])}</p>
                    """,
                    unsafe_allow_html=True,
                )

                col_a, col_b = st.columns(2)
                with col_a:
                    st.markdown("**Required Technical Skills**")
                    req_pills = [f"{s}: {v}/100" for s, v in career["required_technical_skills"].items()]
                    st.markdown(skill_pills_html(req_pills, variant="neutral"), unsafe_allow_html=True)

                    st.markdown("**Tools & Technologies**")
                    tools = career.get("tools_and_technologies", [])
                    if tools:
                        st.markdown(skill_pills_html(tools, variant="match"), unsafe_allow_html=True)

                with col_b:
                    st.markdown("**Typical Responsibilities**")
                    for r in career.get("typical_responsibilities", []):
                        st.markdown(f"- {r}")

                    st.markdown("**Beginner Projects**")
                    for p in career.get("beginner_projects", []):
                        st.markdown(f"- {p}")

                progression = career.get("career_progression", [])
                if progression:
                    prog_html = " <span style='color:#38bdf8;'>→</span> ".join(
                        f"<span class='skill-pill skill-pill-neutral'>{esc(step)}</span>" for step in progression
                    )
                    st.markdown(
                        f"<div style='margin-top:0.6rem;'><b style='font-size:0.86rem;color:#94a3b8;'>Career Progression:</b><div class='pill-wrap'>{prog_html}</div></div>",
                        unsafe_allow_html=True,
                    )

    st.divider()
    render_section_header("Side-by-Side Career Comparison", "Select 2 or more careers to compare requirements")
    names = kb.get_career_names()
    selected_compare = st.multiselect("Select careers to compare", names, default=names[:2])
    if len(selected_compare) >= 2:
        rows = []
        all_skills_union: list[str] = []
        career_objs = []
        for cname in selected_compare:
            c = kb.get_career(cname)
            if c:
                career_objs.append(c)
                for s in c["required_technical_skills"].keys():
                    if s not in all_skills_union:
                        all_skills_union.append(s)
                rows.append(
                    {
                        "Career": c["career_name"],
                        "Domain": c["domain"],
                        "Skill Level": c["skill_level"],
                        "Top Required Skills": ", ".join(c["required_technical_skills"].keys()),
                        "Interests": ", ".join(c["relevant_interests"]),
                    }
                )
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

        # Grouped bar chart + Multi-Career Radar Chart comparing required skill proficiencies
        palette = ["#3b82f6", "#06b6d4", "#10b981", "#f59e0b", "#f43f5e"]
        fig = go.Figure()
        radar_fig = go.Figure()
        for idx, c in enumerate(career_objs):
            req_map = c["required_technical_skills"]
            color = palette[idx % len(palette)]
            fig.add_trace(
                go.Bar(
                    name=c["career_name"],
                    x=all_skills_union,
                    y=[req_map.get(sk, 0) for sk in all_skills_union],
                    marker_color=color,
                    hovertemplate=f"<b>{esc(c['career_name'])}</b><br>%{{x}}: %{{y}}/100<extra></extra>",
                )
            )
            if len(all_skills_union) >= 3:
                vals = [req_map.get(sk, 0) for sk in all_skills_union]
                radar_fig.add_trace(
                    go.Scatterpolar(
                        r=vals + [vals[0]],
                        theta=all_skills_union + [all_skills_union[0]],
                        name=c["career_name"],
                        fill="toself",
                        opacity=0.65,
                        line=dict(color=color, width=2),
                        hovertemplate=f"<b>{esc(c['career_name'])}</b><br>%{{theta}}: %{{r}}/100<extra></extra>",
                    )
                )

        apply_plotly_theme(fig, height=360, title="Required Technical Skill Thresholds Comparison")
        fig.update_layout(barmode="group", yaxis=dict(range=[0, 105], title="Required Proficiency (0–100)"))

        if len(all_skills_union) >= 3:
            apply_plotly_theme(radar_fig, height=360, title="Multi-Career Skill Profile Radar")
            radar_fig.update_layout(
                polar=dict(
                    bgcolor="rgba(17,24,39,0.45)",
                    radialaxis=dict(visible=True, range=[0, 100], gridcolor="rgba(148,163,184,0.16)"),
                    angularaxis=dict(gridcolor="rgba(148,163,184,0.16)"),
                ),
                legend=dict(orientation="h", yanchor="bottom", y=-0.18, xanchor="center", x=0.5),
            )
            cmp1, cmp2 = st.columns([1.15, 1])
            with cmp1:
                st.plotly_chart(fig, use_container_width=True)
            with cmp2:
                st.plotly_chart(radar_fig, use_container_width=True)
        else:
            st.plotly_chart(fig, use_container_width=True)
