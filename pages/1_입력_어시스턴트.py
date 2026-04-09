import streamlit as st
from datetime import datetime

from components.branding import render_home_title_with_symbol
from components.candidate_items import render_candidate_items
from components.profile_header import render_profile_header
from services.assistant_service import rewrite_with_gpt
from services.candidate_service import get_candidates
from services.employee_service import add_career_event, add_career_note, get_career_events
from utils.constants import ROLE_TYPES, TASK_TYPES
from utils.mock_loader import bootstrap_mock_data


def _touch_profile_sync() -> None:
    # my page가 항상 최신 데이터를 읽도록 동기화 토큰 갱신
    st.session_state.profile_data_sync_token = datetime.now().isoformat(timespec="seconds")


def _inject_input_assistant_styles() -> None:
    st.markdown(
        """
        <style>
          .block-container {
            padding-top: 1.2rem;
            padding-bottom: 4rem;
          }
          [data-testid="stVerticalBlockBorderWrapper"] {
            border-radius: 14px;
            border: 1px solid #e2e8f0;
            background: #ffffff;
          }
          .ia-title {
            font-size: 1.85rem;
            font-weight: 800;
            color: #0f172a;
            margin-bottom: 0.15rem;
          }
          .ia-subtitle {
            color: #64748b;
            margin-bottom: 0.8rem;
          }
          .ia-panel-title {
            font-size: 1.05rem;
            font-weight: 700;
            color: #0f172a;
            margin-bottom: 0.35rem;
          }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _collect_form_text() -> str:
    """현재 세션에 임시 저장된 폼 텍스트를 수집한다."""
    parts: list[str] = []
    for key in ("ia_description", "ia_result_summary"):
        val = st.session_state.get(key, "")
        if val:
            parts.append(val)
    if not parts:
        return "입력된 업무 개요 또는 성과 내용이 없습니다."
    return "\n\n".join(parts)


def render_ai_helpers(employee: dict) -> None:
    with st.container(border=True):
        st.markdown("<div class='ia-panel-title'>AI 어시스턴트</div>", unsafe_allow_html=True)
        st.caption("아래 버튼을 누르면 위 폼에 입력한 업무 개요/성과를 GPT가 변환합니다.")
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            if st.button("업무 개요 초안 만들기", use_container_width=True):
                with st.spinner("GPT 생성 중..."):
                    result = rewrite_with_gpt(_collect_form_text(), "draft", employee)
                st.session_state.ai_helper_result = result
        with c2:
            if st.button("성과 중심으로 다시 쓰기", use_container_width=True):
                with st.spinner("GPT 생성 중..."):
                    result = rewrite_with_gpt(_collect_form_text(), "achievement", employee)
                st.session_state.ai_helper_result = result
        with c3:
            if st.button("공적조서 문체로 바꾸기", use_container_width=True):
                with st.spinner("GPT 생성 중..."):
                    result = rewrite_with_gpt(_collect_form_text(), "gongjeok", employee)
                st.session_state.ai_helper_result = result
        with c4:
            if st.button("평가서용 3줄 요약 만들기", use_container_width=True):
                with st.spinner("GPT 생성 중..."):
                    result = rewrite_with_gpt(_collect_form_text(), "eval_summary", employee)
                st.session_state.ai_helper_result = result

        if st.session_state.get("ai_helper_result"):
            st.markdown("**AI 결과:**")
            st.success(st.session_state["ai_helper_result"])


def main() -> None:
    bootstrap_mock_data()
    _inject_input_assistant_styles()
    render_home_title_with_symbol("재경부 HR Navigator")
    st.markdown("<div class='ia-title'>내 이력 관리 (마이페이지)</div>", unsafe_allow_html=True)
    st.markdown(
        "<div class='ia-subtitle'>나만의 상세한 업무 성과와 이력을 추가하고 관리하세요.</div>",
        unsafe_allow_html=True,
    )

    employee = render_profile_header()
    if employee.get("id") == "hr_admin":
        st.info("인사담당자는 관리자 페이지를 사용하세요.")
        return
    employee_id = employee["id"]
    events = get_career_events(employee_id)

    left, right = st.columns([1.2, 1])
    with left:
        with st.container(border=True):
            st.markdown("<div class='ia-panel-title'>기본 업무 정보</div>", unsafe_allow_html=True)
            with st.form("career_event_form"):
                col1, col2 = st.columns(2)
                with col1:
                    start_date = st.date_input("시작일")
                with col2:
                    end_date = st.date_input("종료일")
                department = st.text_input("소속 부서/기관", value=employee.get("department", ""))
                title = st.text_input("업무명", placeholder="예: 2026 AI 국가 전략 수립 지원")
                task_type = st.selectbox("업무 유형", TASK_TYPES)
                role_type = st.selectbox("수행 역할", ROLE_TYPES)
                description = st.text_area("업무 개요", key="ia_description")
                result_summary = st.text_area("주요 성과", key="ia_result_summary")
                keywords_text = st.text_input("키워드 (콤마로 구분)")
                submitted = st.form_submit_button("이 업무 카드 저장하기", use_container_width=True)
                if submitted:
                    keywords = [item.strip() for item in keywords_text.split(",") if item.strip()]
                    full_description = description
                    if result_summary:
                        full_description = f"{description}\n\n주요 성과: {result_summary}"
                    add_career_event(
                        employee_id,
                        {
                            "start_date": start_date.isoformat(),
                            "end_date": end_date.isoformat(),
                            "department": department,
                            "title": title,
                            "description": full_description,
                            "keywords": keywords,
                            "task_type": task_type,
                            "role_type": role_type,
                        },
                    )
                    st.success("업무 카드를 저장했습니다.")
                    _touch_profile_sync()
                    st.rerun()

        with st.container(border=True):
            st.markdown("<div class='ia-panel-title'>성과 및 기여 상세</div>", unsafe_allow_html=True)
            event_options = {row["id"]: row.get("title", row["id"]) for row in events}
            with st.form("career_note_form"):
                linked_event_id = st.selectbox(
                    "연결할 업무 카드",
                    options=[""] + list(event_options.keys()),
                    format_func=lambda event_id: "선택 안함" if event_id == "" else event_options[event_id],
                )
                contrib = st.text_area("내가 특히 기여한 점")
                quantitative = st.text_area("정량적 성과")
                qualitative = st.text_area("정성적 성과")
                memo = st.text_area("향후 성과평가/공적조서 활용용 메모")
                note_submitted = st.form_submit_button("메모 저장", use_container_width=True)
                if note_submitted:
                    notes = [
                        ("기여", contrib),
                        ("정량성과", quantitative),
                        ("정성성과", qualitative),
                        ("평가메모", memo),
                    ]
                    saved = 0
                    for note_type, content in notes:
                        if content.strip():
                            add_career_note(
                                employee_id,
                                linked_event_id or None,
                                note_type,
                                content.strip(),
                            )
                            saved += 1
                    st.success(f"메모 {saved}건을 저장했습니다.")
                    _touch_profile_sync()
                    st.rerun()

        render_ai_helpers(employee)

    with right:
        with st.container(border=True):
            st.markdown("<div class='ia-panel-title'>AI 이력 추천 (미등록 후보)</div>", unsafe_allow_html=True)
            st.caption("후보 판단 이유 한 줄은 LLM 생성 결과를 저장해 보여주는 구조입니다.")
            candidates = get_candidates(employee_id)
            render_candidate_items(employee_id, candidates)


main()
