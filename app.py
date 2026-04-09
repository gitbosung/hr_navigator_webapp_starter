import streamlit as st

from components.branding import render_fixed_footer_logo
from services.employee_service import get_employees
from utils.mock_loader import bootstrap_mock_data


st.set_page_config(page_title="재경부 HR Navigator", page_icon="📌", layout="wide")


def _sync_current_employee() -> str:
    bootstrap_mock_data()
    employees = get_employees()
    default_id = employees[0]["id"] if employees else "hr_admin"
    selector_value = st.session_state.get("demo_user_selector")
    current = st.session_state.get("current_employee_id", default_id)
    if selector_value:
        current = selector_value
    st.session_state.current_employee_id = current
    return current


current_user_id = _sync_current_employee()

pages = [
    st.Page("pages/my_page.py", title="내 정보", icon="🏠"),
    st.Page("pages/1_입력_어시스턴트.py", title="이력 입력 어시스턴트", icon="🧾"),
    st.Page("pages/2_문서_생성기.py", title="맞춤형 이력 문서 생성기", icon="📄"),
]

if current_user_id == "hr_admin":
    pages.append(st.Page("pages/3_관리자_페이지.py", title="관리자 페이지", icon="🧑‍💼"))

navigation = st.navigation(pages)
render_fixed_footer_logo()
navigation.run()
