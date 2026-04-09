import streamlit as st

from components.assistant_panel import render_assistant_panel
from components.branding import render_home_title_with_symbol
from components.profile_header import render_profile_header
from components.profile_summary_card import render_profile_summary_card
from components.radar_chart import render_radar_chart
from components.recommendation_preview import render_recommendation_preview
from components.timeline_preview import render_timeline_preview
from services.analysis_service import get_latest_analysis_result
from services.employee_service import get_career_events, get_employee_tags
from services.recommendation_service import get_recommendations
from utils.mock_loader import bootstrap_mock_data


def _sync_from_input_assistant() -> None:
    token = st.session_state.get("profile_data_sync_token")
    if not token:
        return
    last_seen = st.session_state.get("last_seen_profile_sync_token")
    if last_seen != token:
        st.session_state.last_seen_profile_sync_token = token
        st.rerun()


def _inject_dashboard_styles() -> None:
    st.markdown(
        """
        <style>
          .block-container {
            padding-top: 1.2rem;
            padding-bottom: 4rem;
          }
          [data-testid="stMetric"] {
            background: #f8fafc;
            border: 1px solid #e2e8f0;
            border-radius: 12px;
            padding: 10px 12px;
          }
          [data-testid="stVerticalBlockBorderWrapper"] {
            border-radius: 14px;
            border: 1px solid #e2e8f0;
            background: #ffffff;
          }
          .dashboard-chip-line {
            color: #475569;
            font-size: 0.9rem;
            margin-top: 0.2rem;
          }
          .dashboard-section-title {
            font-size: 1.05rem;
            font-weight: 700;
            color: #0f172a;
            margin-bottom: 0.4rem;
          }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_dashboard() -> None:
    _sync_from_input_assistant()
    _inject_dashboard_styles()
    render_home_title_with_symbol("재경부 HR Navigator", "개인 경력 대시보드")

    bootstrap_mock_data()
    current_employee = render_profile_header(show_user_search=True)
    if not current_employee:
        st.warning("사용자 정보를 불러올 수 없습니다.")
        return
    if current_employee["id"] == "hr_admin":
        st.info("인사담당자 계정은 관리자 페이지에서 과원 현황을 조회하세요.")
        return

    tags = get_employee_tags(current_employee["id"])
    events = get_career_events(current_employee["id"])
    analysis_result = get_latest_analysis_result(current_employee["id"])
    recommendations = get_recommendations(current_employee["id"])

    with st.container(border=True):
        top_left, top_right = st.columns([4, 1.4])
        with top_left:
            render_profile_summary_card(current_employee, tags, analysis_result)
        with top_right:
            st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)
            if st.button("성과 평가서 자동 생성", use_container_width=True):
                st.info("맞춤형 이력 문서 생성기 페이지에서 생성할 수 있습니다.")
            if st.button("맞춤형 이력서 생성", use_container_width=True):
                st.info("맞춤형 이력 문서 생성기에서 공적조서/평가서/CV를 생성해 보세요.")
            st.caption("추천 업무 기반 문서 생성 기능")

    left_col, right_col = st.columns([1.2, 1])
    with left_col:
        with st.container(border=True):
            st.markdown("<div class='dashboard-section-title'>주요 경력 타임라인</div>", unsafe_allow_html=True)
            render_timeline_preview(events)
    with right_col:
        with st.container(border=True):
            st.markdown("<div class='dashboard-section-title'>AI 강점 분석</div>", unsafe_allow_html=True)
            render_radar_chart(analysis_result)

    with st.container(border=True):
        st.markdown("<div class='dashboard-section-title'>추천 커리어 패스</div>", unsafe_allow_html=True)
        render_recommendation_preview(recommendations, current_employee.get("name"))

    st.markdown("---")
    render_assistant_panel(current_employee, events, analysis_result)


render_dashboard()
