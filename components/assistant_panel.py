from __future__ import annotations

import streamlit as st

from services.assistant_service import generate_assistant_reply, recommended_actions


def render_assistant_panel(employee: dict, events: list[dict], analysis_result: dict) -> None:
    right_col = st.columns([5, 1])[1]
    with right_col:
        open_flag = st.button("🤖 챗봇", use_container_width=True)
    if open_flag:
        st.session_state.assistant_open = not st.session_state.get("assistant_open", False)

    if not st.session_state.get("assistant_open", False):
        return

    with st.expander("작업도우미형 어시스턴트", expanded=True):
        st.caption("추천 액션 버튼 또는 자유질문을 입력하세요.")

        action_cols = st.columns(2)
        actions = recommended_actions()
        for idx, action in enumerate(actions):
            with action_cols[idx % 2]:
                if st.button(action, key=f"assistant_action_{idx}", use_container_width=True):
                    reply = generate_assistant_reply(action, employee, events, analysis_result)
                    st.session_state.last_assistant_reply = reply

        user_prompt = st.text_input("자유 질문", key="assistant_prompt")
        if st.button("질문하기", key="assistant_submit"):
            reply = generate_assistant_reply(user_prompt, employee, events, analysis_result)
            st.session_state.last_assistant_reply = reply

        if st.session_state.get("last_assistant_reply"):
            st.write(st.session_state["last_assistant_reply"])
