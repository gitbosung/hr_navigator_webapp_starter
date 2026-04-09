from __future__ import annotations

from datetime import datetime

import streamlit as st

from services.candidate_service import apply_candidate_to_career, mark_candidate, update_candidate_item


def _touch_profile_sync() -> None:
    st.session_state.profile_data_sync_token = datetime.now().isoformat(timespec="seconds")


def render_candidate_items(employee_id: str, candidates: list[dict]) -> None:
    if not candidates:
        st.caption("이력 추가 추천 항목이 없습니다.")
        return

    for row in candidates:
        reason = row.get("raw_payload", {}).get("candidate_reason", "관련성 분석 문장이 없습니다.")
        item_id = row["id"]
        with st.container(border=True):
            st.markdown(f"**{row.get('title', '-') }**")
            st.caption(
                f"{row.get('source_name', '-') } · {row.get('published_at', '-') }"
            )
            st.write(row.get("summary", "-"))
            st.info(f"후보 판단 이유: {reason}")

            c1, c2, c3, c4 = st.columns(4)
            with c1:
                if st.button("수정", key=f"edit_{item_id}", use_container_width=True):
                    st.session_state[f"edit_mode_{item_id}"] = not st.session_state.get(f"edit_mode_{item_id}", False)
                    st.rerun()
            with c2:
                if st.button("내 경력에 반영", key=f"select_{item_id}", use_container_width=True):
                    apply_candidate_to_career(employee_id, row)
                    _touch_profile_sync()
                    st.success("경력 카드로 반영했습니다.")
                    st.rerun()
            with c3:
                if st.button("관련 없음", key=f"reject_{item_id}", use_container_width=True):
                    mark_candidate(item_id, is_selected=False, is_reviewed=True)
                    st.warning("관련 없음으로 표시했습니다.")
                    st.rerun()
            with c4:
                if st.button("나중에 보기", key=f"later_{item_id}", use_container_width=True):
                    mark_candidate(item_id, is_selected=None, is_reviewed=False)
                    st.info("나중에 보기로 유지했습니다.")
                    st.rerun()

            if st.session_state.get(f"edit_mode_{item_id}", False):
                st.markdown("##### 추천 항목 수정")
                edited_source = st.text_input(
                    "출처",
                    value=row.get("source_name", ""),
                    key=f"edit_source_{item_id}",
                )
                edited_date = st.text_input(
                    "게시일",
                    value=row.get("published_at", ""),
                    key=f"edit_date_{item_id}",
                )
                edited_title = st.text_input(
                    "제목",
                    value=row.get("title", ""),
                    key=f"edit_title_{item_id}",
                )
                edited_summary = st.text_area(
                    "요약",
                    value=row.get("summary", ""),
                    key=f"edit_summary_{item_id}",
                    height=100,
                )
                ec1, ec2 = st.columns(2)
                with ec1:
                    if st.button("수정 저장", key=f"save_edit_{item_id}", use_container_width=True):
                        update_candidate_item(
                            item_id,
                            title=edited_title,
                            summary=edited_summary,
                            source_name=edited_source,
                            published_at=edited_date,
                        )
                        _touch_profile_sync()
                        st.session_state[f"edit_mode_{item_id}"] = False
                        st.success("추천 항목을 수정했습니다.")
                        st.rerun()
                with ec2:
                    if st.button("수정 취소", key=f"cancel_edit_{item_id}", use_container_width=True):
                        st.session_state[f"edit_mode_{item_id}"] = False
                        st.rerun()
