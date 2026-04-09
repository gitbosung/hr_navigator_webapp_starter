from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st


def render_radar_chart(analysis_result: dict) -> None:
    radar_scores = analysis_result.get("radar_scores", {})
    if not radar_scores:
        st.caption("강점 분석 데이터가 없습니다.")
        return

    categories = list(radar_scores.keys())
    values = list(radar_scores.values())
    categories.append(categories[0])
    values.append(values[0])

    fig = go.Figure()
    fig.add_trace(
        go.Scatterpolar(
            r=values,
            theta=categories,
            fill="toself",
            name="강점 점수",
        )
    )
    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 5])),
        showlegend=False,
        margin=dict(l=20, r=20, t=30, b=20),
    )
    st.plotly_chart(fig, use_container_width=True)

    top_strengths = analysis_result.get("top_strengths", [])
    insight = analysis_result.get("insight", "")
    if top_strengths:
        st.write("**Top Strengths**: " + ", ".join(top_strengths))
    if insight:
        st.success(insight)
