"""Shared UI/UX HTML & Plotly helpers for CareerPath AI."""

from __future__ import annotations

import html
from typing import Iterable

import plotly.graph_objects as go
import streamlit as st


def esc(value: object) -> str:
    """Safely escape text for HTML rendering."""
    return html.escape("" if value is None else str(value))


def apply_plotly_theme(fig: go.Figure, height: int = 340, title: str | None = None) -> go.Figure:
    """Apply consistent dark SaaS Plotly styling with transparent backgrounds."""
    layout_kwargs: dict = {
        "template": "plotly_dark",
        "paper_bgcolor": "rgba(0,0,0,0)",
        "plot_bgcolor": "rgba(17,24,39,0.45)",
        "height": height,
        "font": {"family": "Inter, -apple-system, sans-serif", "color": "#e2e8f0", "size": 12},
        "margin": dict(l=16, r=16, t=42 if title else 16, b=16),
        "xaxis": {"gridcolor": "rgba(148,163,184,0.12)", "zerolinecolor": "rgba(148,163,184,0.2)"},
        "yaxis": {"gridcolor": "rgba(148,163,184,0.12)", "zerolinecolor": "rgba(148,163,184,0.2)"},
    }
    if title:
        layout_kwargs["title"] = {
            "text": title,
            "font": {"size": 15, "color": "#f8fafc", "family": "Inter, sans-serif"},
            "x": 0.01,
        }
    fig.update_layout(**layout_kwargs)
    return fig


def render_hero_banner(eyebrow: str, title: str, subtitle: str) -> None:
    """Render an executive hero banner at the top of a page."""
    st.markdown(
        f"""
        <div class="hero-banner">
            <div class="hero-eyebrow">{esc(eyebrow)}</div>
            <div class="hero-title">{esc(title)}</div>
            <div class="hero-subtitle">{esc(subtitle)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_card(
    label: str,
    value: object,
    sub_caption: str = "",
    icon: str = "◆",
    accent_color: str = "#3b82f6",
) -> None:
    """Render a styled dark KPI card."""
    st.markdown(
        f"""
        <div class="kpi-card" style="border-top: 2px solid {esc(accent_color)};">
            <div class="kpi-header">
                <span class="kpi-label">{esc(label)}</span>
                <span class="kpi-icon" style="color: {esc(accent_color)};">{esc(icon)}</span>
            </div>
            <div class="kpi-value">{esc(value)}</div>
            <div class="kpi-sub">{esc(sub_caption)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def match_badge_html(category: str) -> str:
    """Return HTML badge pill for a match category."""
    cat_lower = category.lower()
    if "excellent" in cat_lower:
        cls = "badge-excellent"
    elif "strong" in cat_lower:
        cls = "badge-strong"
    elif "moderate" in cat_lower:
        cls = "badge-moderate"
    else:
        cls = "badge-low"
    return f'<span class="{cls}">{esc(category)}</span>'


def skill_pills_html(items: Iterable[str], variant: str = "neutral") -> str:
    """Render a flex-wrapped group of skill pills."""
    cls_map = {
        "match": "skill-pill-match",
        "missing": "skill-pill-missing",
        "amber": "skill-pill-amber",
        "neutral": "skill-pill-neutral",
    }
    cls = cls_map.get(variant, "skill-pill-neutral")
    pills = "".join(f'<span class="skill-pill {cls}">{esc(item)}</span>' for item in items)
    return f'<div class="pill-wrap">{pills}</div>'


def render_section_header(title: str, caption: str = "") -> None:
    """Render a clean section header with optional right-aligned caption."""
    cap_html = f'<span class="section-caption">{esc(caption)}</span>' if caption else ""
    st.markdown(
        f"""
        <div class="section-header">
            <span class="section-title">{esc(title)}</span>
            {cap_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_empty_state(title: str, description: str) -> None:
    """Render an onboarding/empty-state callout card."""
    st.markdown(
        f"""
        <div class="empty-state-card">
            <div class="empty-state-title">{esc(title)}</div>
            <div class="empty-state-desc">{esc(description)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
