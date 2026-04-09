from __future__ import annotations

from datetime import datetime

import streamlit as st


IMPORTANT_KEYWORDS = [
    "점검",
    "대응",
    "회의",
    "전략",
    "조정",
    "정책",
    "브리핑",
    "협의",
    "성과",
]


def _parse_date(value: str) -> datetime:
    try:
        return datetime.strptime(value, "%Y-%m-%d")
    except Exception:
        return datetime.min


def _importance_score(row: dict) -> int:
    title = str(row.get("title", ""))
    desc = str(row.get("description", ""))
    text = f"{title} {desc}"
    score = 0

    # 정책 핵심 키워드가 포함될수록 우선 노출
    score += sum(3 for keyword in IMPORTANT_KEYWORDS if keyword in text)

    # 사용자가 반영한/확정 데이터 우선
    if row.get("user_confirmed", False):
        score += 2
    source_type = str(row.get("source_type", ""))
    if source_type in {"manual", "external_news"}:
        score += 1

    # 상세 설명이 있는 항목 우선
    if len(desc) >= 80:
        score += 2
    elif len(desc) >= 40:
        score += 1

    return score


def _sorted_events(events: list[dict]) -> list[dict]:
    return sorted(
        events,
        key=lambda row: (
            _importance_score(row),
            _parse_date(str(row.get("start_date", ""))),
        ),
        reverse=True,
    )


def _render_event_card(row: dict, rank: int | None = None) -> None:
    badge = f"🏷️ 우선 {rank}" if rank is not None else "상세"
    st.markdown(
        f"**{row.get('title', '-') }** ({badge})  \n"
        f"{row.get('start_date', '-') } ~ {row.get('end_date', '-') } · {row.get('department', '-')}"
    )
    st.write(row.get("description", "-"))
    keywords = row.get("keywords", [])
    if keywords:
        st.caption("키워드: " + ", ".join(keywords))


def render_timeline_preview(events: list[dict]) -> None:
    if not events:
        st.caption("경력 카드가 없습니다.")
        return

    prioritized = _sorted_events(events)
    top_events = prioritized[:5]

    for idx, row in enumerate(top_events, start=1):
        with st.container(border=True):
            _render_event_card(row, rank=idx)

    if len(prioritized) > 5:
        with st.expander(f"전체 경력 보기 ({len(prioritized)}건)"):
            for row in prioritized:
                with st.container(border=True):
                    _render_event_card(row)
