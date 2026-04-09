from typing import Any
from datetime import date

import pandas as pd
import streamlit as st

from components.branding import render_home_title_with_symbol
from components.profile_header import render_profile_header
from services.document_ai_service import generate_doc_form_data_with_gpt
from services.document_service import (
    get_latest_generated_documents,
    get_notes_for_document,
    save_generated_document,
)
from services.docx_template_service import (
    build_cv_en_docx,
    build_cv_ko_docx,
    build_gongjeok_docx,
    build_performance_review_docx,
)
from services.employee_service import get_career_events
from utils.mock_loader import bootstrap_mock_data


DOC_FORM_LABELS = {
    "gongjeok": "공적조서",
    "evaluation": "공무원 근무성적평가서(초안)",
    "cv_ko": "CV(한글)",
    "cv_en": "CV(영문)",
}


def _build_gongjeok_preview(data: dict[str, Any]) -> str:
    return "\n".join(
        [
            f"## {DOC_FORM_LABELS['gongjeok']}",
            "",
            f"- 성명: {data.get('name', '')}",
            f"- 생년월일: {data.get('birth_date', '')}",
            f"- 소속/직위/직급: {data.get('department', '')} / {data.get('position', '')} / {data.get('grade', '')}",
            "",
            "### 공적요지",
            data.get("summary_50", ""),
            "",
            "### 공적사항(1000자 이내)",
            data.get("achievements_1000", ""),
        ]
    )


def _build_evaluation_preview(data: dict[str, Any]) -> str:
    lines = [
        f"## {DOC_FORM_LABELS['evaluation']}",
        "",
        f"- 성명: {data.get('name', '')}",
        f"- 소속/직위/직급: {data.get('department', '')} / {data.get('position', '')} / {data.get('grade', '')}",
        f"- 평가대상기간: {data.get('evaluation_period', '')}",
        "",
        "### 담당업무",
        data.get("responsibilities", ""),
        "",
        "### 성과목표/단위과제 및 주요실적",
    ]
    for idx, row in enumerate(data.get("task_rows", []), start=1):
        lines.append(
            f"{idx}. {row.get('task', '')} (비중 {row.get('weight', '')}%) - {row.get('result', '')}"
        )
    lines.extend(
        [
            "",
            "### 평가자 의견",
            f"- 근무실적 우수한 점: {data.get('strengths_performance', '')}",
            f"- 직무수행능력 우수한 점: {data.get('strengths_competency', '')}",
            f"- 보완할 점: {data.get('improvements', '')}",
        ]
    )
    return "\n".join(lines)


def _build_cv_ko_preview(data: dict[str, Any]) -> str:
    return "\n".join(
        [
            f"## {DOC_FORM_LABELS['cv_ko']}",
            "",
            f"**{data.get('name', '')}**",
            f"- 소속: {data.get('department', '')} / {data.get('position', '')}",
            f"- Email: {data.get('email', '')}",
            f"- Phone: {data.get('phone', '')}",
            "",
            "### 경력 요약",
            data.get("summary_ko", ""),
            "",
            "### 핵심 역량",
            data.get("skills_ko", ""),
            "",
            "### 주요 성과",
            data.get("achievements_ko", ""),
        ]
    )


def _build_cv_en_preview(data: dict[str, Any]) -> str:
    return "\n".join(
        [
            f"## {DOC_FORM_LABELS['cv_en']}",
            "",
            f"**{data.get('name_en', '')}**",
            f"- Email: {data.get('email', '')}",
            f"- Phone: {data.get('phone', '')}",
            "",
            "### Professional Summary",
            data.get("summary_en", ""),
            "",
            "### Key Skills",
            data.get("skills_en", ""),
            "",
            "### Public Service Achievements",
            data.get("achievements_en", ""),
        ]
    )


def _render_gongjeok_layout(data: dict[str, Any]) -> None:
    st.markdown("### 공 적 조 서")
    st.markdown(
        f"""
| 항목 | 내용 | 항목 | 내용 |
|---|---|---|---|
| 성명 | {data.get("name", "")} | 생년월일 | {data.get("birth_date", "")} |
| 소속 | {data.get("department", "")} | 직위/직급 | {data.get("position", "")} / {data.get("grade", "")} |
| 주소 | {data.get("address", "")} | 재직기간 | {data.get("employment_period", "")} |
| 추천훈격 | {data.get("recommended_award", "")} | 추천순위 | {data.get("recommended_rank", "")} |
"""
    )
    st.markdown("#### 1) 공적요지")
    st.write(data.get("summary_50", ""))
    st.markdown("#### 2) 공적사항 (1,000자 이내)")
    st.write(data.get("achievements_1000", ""))


def _render_evaluation_layout(data: dict[str, Any]) -> None:
    st.markdown("### 공무원 근무성적평가서(초안)")
    st.markdown(
        f"""
| 성명 | 소속 | 직위 | 직급 | 현직급임용일 |
|---|---|---|---|---|
| {data.get("name", "")} | {data.get("department", "")} | {data.get("position", "")} | {data.get("grade", "")} | {data.get("current_grade_date", "")} |
"""
    )
    st.markdown(f"**평가대상기간**: {data.get('evaluation_period', '')}")
    st.markdown("#### 담당업무")
    st.write(data.get("responsibilities", ""))

    task_rows = data.get("task_rows", [])
    df = pd.DataFrame(
        [
            {
                "연번": idx + 1,
                "성과목표/단위과제": row.get("task", ""),
                "업무비중(%)": row.get("weight", ""),
                "주요실적": row.get("result", ""),
            }
            for idx, row in enumerate(task_rows)
        ]
    )
    if not df.empty:
        st.markdown("#### 근무실적")
        st.dataframe(df, hide_index=True, width="stretch")

    st.markdown("#### 평가자 의견 및 종합평가")
    st.markdown(
        f"""
| 구분 | 내용 |
|---|---|
| 근무실적 우수한 점 | {data.get("strengths_performance", "")} |
| 직무수행능력 우수한 점 | {data.get("strengths_competency", "")} |
| 보완할 점 | {data.get("improvements", "")} |
"""
    )


def _render_cv_ko_layout(data: dict[str, Any]) -> None:
    st.markdown("### 이력서 (CV)")
    st.markdown(f"## {data.get('name', '')}")
    st.caption(f"{data.get('department', '')} / {data.get('position', '')} | {data.get('email', '')} | {data.get('phone', '')}")

    st.markdown("#### 경력 요약")
    st.write(data.get("summary_ko", ""))

    education_rows = data.get("education_rows", [])
    if education_rows:
        st.markdown("#### 학력")
        edu_df = pd.DataFrame(
            [{"기간": row.get("period", ""), "학교": row.get("school", ""), "전공": row.get("major", "")} for row in education_rows]
        )
        st.dataframe(edu_df, hide_index=True, width="stretch")

    experience_rows = data.get("experience_rows", [])
    if experience_rows:
        st.markdown("#### 주요 경력")
        exp_df = pd.DataFrame(
            [
                {
                    "기간": row.get("period", ""),
                    "기관": row.get("organization", ""),
                    "업무": row.get("role", ""),
                    "상세": row.get("details", ""),
                }
                for row in experience_rows
            ]
        )
        st.dataframe(exp_df, hide_index=True, width="stretch")

    st.markdown("#### 핵심 역량")
    st.write(data.get("skills_ko", ""))
    st.markdown("#### 주요 성과")
    st.write(data.get("achievements_ko", ""))
    st.markdown("#### 어학 및 자격")
    st.write(data.get("language_scores", ""))


def _render_cv_en_layout(data: dict[str, Any]) -> None:
    st.markdown("### Curriculum Vitae")
    st.markdown(f"## {data.get('name_en', '')}")
    st.caption(f"{data.get('email', '')} | {data.get('phone', '')} | {data.get('address_en', '')}")

    st.markdown("#### Professional Summary")
    st.write(data.get("summary_en", ""))

    education_rows = data.get("education_rows", [])
    if education_rows:
        st.markdown("#### Education")
        edu_df = pd.DataFrame(
            [{"Period": row.get("period", ""), "School": row.get("school", ""), "Major": row.get("major", "")} for row in education_rows]
        )
        st.dataframe(edu_df, hide_index=True, width="stretch")

    experience_rows = data.get("experience_rows", [])
    if experience_rows:
        st.markdown("#### Professional Experience")
        exp_df = pd.DataFrame(
            [
                {
                    "Period": row.get("period", ""),
                    "Organization": row.get("organization", ""),
                    "Role": row.get("role", ""),
                    "Details": row.get("details", ""),
                }
                for row in experience_rows
            ]
        )
        st.dataframe(exp_df, hide_index=True, width="stretch")

    st.markdown("#### Key Skills")
    st.write(data.get("skills_en", ""))
    st.markdown("#### Public Service Achievements")
    st.write(data.get("achievements_en", ""))
    st.markdown("#### Language & Test Scores")
    st.write(data.get("language_scores", ""))


def _render_document_layout(doc_kind: str, data: dict[str, Any]) -> None:
    if doc_kind == "gongjeok":
        _render_gongjeok_layout(data)
    elif doc_kind == "evaluation":
        _render_evaluation_layout(data)
    elif doc_kind == "cv_ko":
        _render_cv_ko_layout(data)
    else:
        _render_cv_en_layout(data)


def main() -> None:
    bootstrap_mock_data()
    render_home_title_with_symbol("재경부 HR Navigator")
    st.title("맞춤형 이력 문서 생성기")
    st.caption("문서유형만 선택하면 GPT가 자동으로 양식 내용을 생성하고 DOCX로 내보냅니다.")

    employee = render_profile_header()
    if employee.get("id") == "hr_admin":
        st.info("인사담당자는 관리자 페이지를 사용하세요.")
        return
    employee_id = employee["id"]
    events = get_career_events(employee_id)
    notes = get_notes_for_document(employee_id)

    left, right = st.columns([1, 1.2])
    with left:
        doc_kind = st.selectbox(
            "문서 유형 선택",
            options=list(DOC_FORM_LABELS.keys()),
            format_func=lambda key: DOC_FORM_LABELS[key],
        )
        _selected_period = st.date_input(
            "기간 선택",
            value=(date(2024, 1, 1), date(2024, 12, 31)),
        )
        st.caption("선택한 유형에 맞춰 경력카드/메모 기반으로 자동 생성합니다.")
        generate_clicked = st.button("GPT로 문서 생성", width="stretch")
        if generate_clicked:
            with st.spinner("GPT가 문서를 작성하고 있습니다..."):
                form_data = generate_doc_form_data_with_gpt(
                    employee=employee,
                    events=events,
                    notes=notes,
                    doc_kind=doc_kind,
                )
            if doc_kind == "gongjeok":
                doc_bytes = build_gongjeok_docx(form_data)
                preview = _build_gongjeok_preview(form_data)
                title = DOC_FORM_LABELS["gongjeok"]
            elif doc_kind == "evaluation":
                doc_bytes = build_performance_review_docx(form_data)
                preview = _build_evaluation_preview(form_data)
                title = DOC_FORM_LABELS["evaluation"]
            elif doc_kind == "cv_ko":
                doc_bytes = build_cv_ko_docx(form_data)
                preview = _build_cv_ko_preview(form_data)
                title = DOC_FORM_LABELS["cv_ko"]
            else:
                doc_bytes = build_cv_en_docx(form_data)
                preview = _build_cv_en_preview(form_data)
                title = DOC_FORM_LABELS["cv_en"]

            st.session_state.generated_docx = {
                "doc_kind": doc_kind,
                "title": title,
                "preview": preview,
                "form_data": form_data,
                "bytes": doc_bytes,
            }

            save_generated_document(
                employee_id=employee_id,
                doc_kind=doc_kind,
                title=title,
                content=preview,
                source_event_ids=[row["id"] for row in events[:3]],
                metadata={"output": "docx", "mode": "gpt_autofill"},
            )
            st.success("자동 생성이 완료되었습니다. 우측에서 미리보기/다운로드가 가능합니다.")

        latest_docs = get_latest_generated_documents(employee_id)
        if latest_docs:
            st.markdown("#### 최근 생성 문서")
            for row in latest_docs:
                st.caption(f"- {row.get('title', '-')}: {row.get('created_at', '-')}")

    with right:
        doc = st.session_state.get("generated_docx")
        if not doc:
            st.info("좌측에서 문서를 생성하면 양식형 결과가 표시됩니다.")
            return
        st.subheader(doc["title"])
        st.caption("아래는 내보내기 전 문서 미리보기입니다.")
        _render_document_layout(doc["doc_kind"], doc.get("form_data", {}))
        with st.expander("텍스트 미리보기"):
            st.markdown(doc["preview"])
        st.download_button(
            "다운로드 (.docx)",
            data=doc["bytes"],
            file_name=f"{doc['doc_kind']}_{employee_id}.docx",
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            width="stretch",
        )


main()
