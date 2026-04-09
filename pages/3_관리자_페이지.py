from io import BytesIO

import pandas as pd
import streamlit as st

from components.profile_header import render_profile_header
from services.admin_service import get_department_members, get_org_filters
from utils.mock_loader import bootstrap_mock_data


def main() -> None:
    bootstrap_mock_data()
    st.title("관리자 페이지")
    st.caption("실/국 및 과 단위로 과원 현황을 조회합니다.")

    selected_user = render_profile_header()
    if not selected_user or selected_user.get("id") != "hr_admin":
        st.warning("관리자 페이지는 '인사담당자' 계정 선택 시에만 사용 가능합니다.")
        return

    silguk_list, gwa_map = get_org_filters()
    col1, col2 = st.columns(2)
    with col1:
        selected_silguk = st.selectbox("실/국 선택", silguk_list)
    with col2:
        selected_gwa = st.selectbox("과 선택", gwa_map.get(selected_silguk, []))

    rows = get_department_members(selected_silguk, selected_gwa)
    if not rows:
        st.info("선택한 조직의 과원 데이터가 없습니다.")
        return

    df = pd.DataFrame(rows)

    st.markdown("#### 조회 옵션")
    opt1, opt2, opt3 = st.columns([1.4, 1, 1])
    with opt1:
        search_keyword = st.text_input("이름/직책/강점/성과 검색", placeholder="예: 정책, 데이터, 김정민")
    with opt2:
        sort_column = st.selectbox("정렬 기준", options=df.columns.tolist(), index=0)
    with opt3:
        sort_order = st.selectbox("정렬 순서", options=["오름차순", "내림차순"], index=0)

    if search_keyword.strip():
        keyword = search_keyword.strip().lower()
        mask = df.apply(
            lambda row: keyword in " ".join([str(item).lower() for item in row.values]),
            axis=1,
        )
        df = df[mask]

    df = df.sort_values(by=sort_column, ascending=(sort_order == "오름차순"))

    st.markdown("#### 과원 현황")
    st.dataframe(df, use_container_width=True, hide_index=True)

    if df.empty:
        st.info("검색 결과가 없습니다.")
        return

    st.markdown("#### 다운로드")
    down1, down2 = st.columns(2)
    with down1:
        csv_bytes = df.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            "CSV 다운로드",
            data=csv_bytes,
            file_name=f"admin_members_{selected_silguk}_{selected_gwa}.csv",
            mime="text/csv",
            use_container_width=True,
        )
    with down2:
        buffer = BytesIO()
        with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
            df.to_excel(writer, sheet_name="과원현황", index=False)
        st.download_button(
            "엑셀 다운로드 (.xlsx)",
            data=buffer.getvalue(),
            file_name=f"admin_members_{selected_silguk}_{selected_gwa}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )


main()
