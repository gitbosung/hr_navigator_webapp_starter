from __future__ import annotations

import streamlit as st


TARGET_CAREER_PATHS = {
    "성지현": {
        "보직_title": "경제정책국 종합정책과 정책조정 담당",
        "유학/파견_country": "영국",
    },
    "최인철": {
        "보직_title": "국제금융국 외환분석과 공급망리스크 대응 담당",
        "유학/파견_country": "미국",
    },
    "김의택": {
        "보직_title": "경제정책국 재정기획과 정책혁신 기획 담당",
        "유학/파견_country": "미국",
    },
}


def _normalize_category(value: str) -> str:
    return value.replace(" ", "").replace("·", "/").strip()


def _decorate_recommendation(
    category: str, title: str, reason: str, employee_name: str | None
) -> tuple[str, str]:
    if not employee_name or employee_name not in TARGET_CAREER_PATHS:
        return title, reason

    config = TARGET_CAREER_PATHS[employee_name]
    normalized = _normalize_category(category)

    if normalized == "보직":
        title = config["보직_title"]
        reason = f"{reason}. 직제상 존재하는 국·과 업무에 바로 연결 가능한 역량이라 단기 전환에 유리합니다."
        return title, reason

    if normalized in {"유학/파견", "유학/파견추천"}:
        country = config["유학/파견_country"]
        if "(추천국가:" not in title:
            title = f"{title} (추천국가: {country})"
        reason = f"{reason}. 현지 정책기관 및 연구 네트워크를 활용해 대외 협상·정책분석 역량을 확장할 수 있습니다."
        return title, reason

    return title, reason


def render_recommendation_preview(items: list[dict], employee_name: str | None = None) -> None:
    if not items:
        st.caption("추천 데이터가 없습니다.")
        return

    cols = st.columns(min(3, len(items)))
    for idx, row in enumerate(items[:3]):
        with cols[idx]:
            with st.container(border=True):
                category = str(row.get("category", row.get("type", "-")))
                title = str(row.get("title", "-"))
                reason = str(row.get("reason", "-"))
                title, reason = _decorate_recommendation(category, title, reason, employee_name)
                st.markdown(f"**[{row.get('category', '-')}] {title}**")
                st.write(reason)
