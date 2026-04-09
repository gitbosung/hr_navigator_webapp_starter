from __future__ import annotations

import streamlit as st

from services.employee_service import get_employees


ADMIN_PROFILE = {
    "id": "hr_admin",
    "name": "인사담당자",
    "department": "-",
    "position": "-",
    "headline": "",
    "profile_image_url": "",
}


def render_profile_header(show_user_search: bool = False) -> dict:
    employees = get_employees() + [ADMIN_PROFILE]
    if not employees:
        st.warning("직원 데이터가 없습니다.")
        return {}

    employee_map = {row["id"]: row for row in employees}
    default_employee_id = employees[0]["id"]
    current_id = st.session_state.get("current_employee_id", default_employee_id)
    if current_id not in employee_map:
        current_id = default_employee_id

    left, right = st.columns([4, 3])
    with left:
        if show_user_search:
            keyword = st.text_input(
                "사용자 검색",
                placeholder="이름 또는 소속으로 검색",
                key="dashboard_user_search",
            ).strip()
            non_admin = [row for row in employees if row["id"] != "hr_admin"]
            filtered = [
                row
                for row in non_admin
                if keyword.lower() in row.get("name", "").lower()
                or keyword.lower() in row.get("department", "").lower()
            ] if keyword else non_admin

            if filtered:
                picked_id = st.selectbox(
                    "검색 결과",
                    options=[row["id"] for row in filtered],
                    format_func=lambda employee_id: (
                        f"{employee_map[employee_id]['name']} · {employee_map[employee_id]['department']}"
                    ),
                    key="dashboard_user_search_pick",
                )
                if st.button("선택", key="dashboard_user_search_apply", use_container_width=False):
                    st.session_state.current_employee_id = picked_id
                    st.session_state.demo_user_selector = picked_id
                    st.rerun()
            else:
                st.caption("검색 결과가 없습니다.")

    with right:
        selected_id = st.selectbox(
            "데모 사용자",
            options=[row["id"] for row in employees],
            index=[row["id"] for row in employees].index(current_id),
            format_func=lambda employee_id: f"{employee_map[employee_id]['name']} · {employee_map[employee_id]['department']}",
            key="demo_user_selector",
        )
        st.session_state.current_employee_id = selected_id
        selected = employee_map[selected_id]
        if selected_id == "hr_admin":
            st.markdown("👤 **인사담당자**  \n🏢 관리자 모드")
        else:
            st.markdown(
                f"👤 **{selected['name']}**  \n"
                f"🏢 {selected.get('department', '-')} / {selected.get('position', '-')}"
            )
    return employee_map[st.session_state.current_employee_id]
