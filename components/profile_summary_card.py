from __future__ import annotations

from pathlib import Path

import streamlit as st

from utils.formatters import chips

APPOINTMENT_DATES = {
    "성지현": "22.12.3",
    "최인철": "24.11.9",
    "김의택": "03.11.7",
}

IMAGE_BY_NAME = {
    "성지현": "성지현.jpg",
    "최인철": "최인철.jpg",
    "김의택": "김의택.jpg",
}


def render_profile_summary_card(profile: dict, tags: list[str], analysis_result: dict) -> None:
    _ = analysis_result
    st.markdown(
        """
        <style>
          .dept-metric-card {
            background: #f8fafc;
            border: 1px solid #e2e8f0;
            border-radius: 12px;
            padding: 10px 12px;
            min-height: 78px;
          }
          .dept-metric-label {
            color: #6b7280;
            font-size: 0.78rem;
            margin-bottom: 6px;
          }
          .dept-metric-value {
            color: #111827;
            font-size: 1.05rem;
            font-weight: 650;
            line-height: 1.25;
            word-break: keep-all;
          }
        </style>
        """,
        unsafe_allow_html=True,
    )
    image_col, info_col = st.columns([1, 5])
    with image_col:
        name = profile.get("name", "")
        image_file = IMAGE_BY_NAME.get(name)
        if image_file:
            image_path = Path(__file__).resolve().parents[1] / "images" / image_file
            if image_path.exists():
                st.image(str(image_path), width=110)
            else:
                st.caption("")
        else:
            st.caption("")

    with info_col:
        a, b, c, d = st.columns(4)
        with a:
            st.metric("이름", profile.get("name", "-"))
        with b:
            department = profile.get("department", "-")
            position = profile.get("position", "-")
            st.markdown(
                f"""
                <div class="dept-metric-card">
                  <div class="dept-metric-label">부서/직급</div>
                  <div class="dept-metric-value">{department}<br>{position}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with c:
            st.metric("임용일", APPOINTMENT_DATES.get(profile.get("name", ""), "-"))
        with d:
            st.metric("핵심 태그 수", str(len(tags)))

    st.info(profile.get("headline", "한 줄 소개 데이터가 없습니다."))
    st.markdown(chips(tags))
