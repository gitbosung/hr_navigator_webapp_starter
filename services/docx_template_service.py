from __future__ import annotations

from io import BytesIO
from typing import Any

from docx import Document
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
from docx.shared import Pt


def _add_title(document: Document, title: str) -> None:
    heading = document.add_paragraph()
    run = heading.add_run(title)
    run.bold = True
    run.font.size = Pt(16)
    heading.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER


def _set_normal_font(document: Document) -> None:
    style = document.styles["Normal"]
    style.font.name = "Malgun Gothic"
    style.font.size = Pt(10.5)


def _add_two_col_row(table: Any, left_key: str, left_val: str, right_key: str, right_val: str) -> None:
    row = table.add_row().cells
    row[0].text = left_key
    row[1].text = left_val
    row[2].text = right_key
    row[3].text = right_val


def build_gongjeok_docx(form_data: dict[str, Any]) -> bytes:
    """공적조서 양식 DOCX를 생성해 바이트로 반환한다."""
    document = Document()
    _set_normal_font(document)
    _add_title(document, "공 적 조 서")
    document.add_paragraph("")

    info_table = document.add_table(rows=1, cols=4)
    info_table.style = "Table Grid"
    info_table.rows[0].cells[0].text = "성명"
    info_table.rows[0].cells[1].text = str(form_data.get("name", ""))
    info_table.rows[0].cells[2].text = "생년월일"
    info_table.rows[0].cells[3].text = str(form_data.get("birth_date", ""))
    _add_two_col_row(
        info_table,
        "소속",
        str(form_data.get("department", "")),
        "직위/직급",
        f"{form_data.get('position', '')} / {form_data.get('grade', '')}",
    )
    _add_two_col_row(
        info_table,
        "주소",
        str(form_data.get("address", "")),
        "재직기간",
        str(form_data.get("employment_period", "")),
    )

    document.add_paragraph("")
    document.add_paragraph("1. 공적요지(50자 내외)").runs[0].bold = True
    document.add_paragraph(str(form_data.get("summary_50", "")))

    document.add_paragraph("")
    document.add_paragraph("2. 공적사항(1,000자 이내)").runs[0].bold = True
    document.add_paragraph(str(form_data.get("achievements_1000", "")))

    document.add_paragraph("")
    reference_table = document.add_table(rows=1, cols=4)
    reference_table.style = "Table Grid"
    reference_table.rows[0].cells[0].text = "추천훈격"
    reference_table.rows[0].cells[1].text = str(form_data.get("recommended_award", ""))
    reference_table.rows[0].cells[2].text = "추천순위"
    reference_table.rows[0].cells[3].text = str(form_data.get("recommended_rank", ""))

    document.add_paragraph("")
    document.add_paragraph("위 기록이 틀림없음을 확인합니다.")
    document.add_paragraph(str(form_data.get("confirm_date", ""))).alignment = WD_PARAGRAPH_ALIGNMENT.RIGHT
    document.add_paragraph(str(form_data.get("confirmer", ""))).alignment = WD_PARAGRAPH_ALIGNMENT.RIGHT

    buffer = BytesIO()
    document.save(buffer)
    return buffer.getvalue()


def build_performance_review_docx(form_data: dict[str, Any]) -> bytes:
    """근무성적평가서 양식 DOCX를 생성해 바이트로 반환한다."""
    document = Document()
    _set_normal_font(document)
    _add_title(document, "공무원 근무성적평가서(초안)")
    document.add_paragraph("")

    document.add_paragraph("I. 평가대상자 기본정보").runs[0].bold = True
    profile_table = document.add_table(rows=1, cols=5)
    profile_table.style = "Table Grid"
    headers = ["성명", "소속", "직위", "직급", "현직급임용일"]
    values = [
        str(form_data.get("name", "")),
        str(form_data.get("department", "")),
        str(form_data.get("position", "")),
        str(form_data.get("grade", "")),
        str(form_data.get("current_grade_date", "")),
    ]
    for idx, header in enumerate(headers):
        profile_table.rows[0].cells[idx].text = f"{header}\n{values[idx]}"

    document.add_paragraph("")
    document.add_paragraph(
        f"평가대상기간: {form_data.get('evaluation_period', '')}"
    )

    document.add_paragraph("")
    document.add_paragraph("II. 담당업무").runs[0].bold = True
    for line in str(form_data.get("responsibilities", "")).splitlines():
        if line.strip():
            document.add_paragraph(f"- {line.strip()}")

    document.add_paragraph("")
    document.add_paragraph("III. 근무실적(성과목표/단위과제 및 주요실적)").runs[0].bold = True
    perf_table = document.add_table(rows=1, cols=4)
    perf_table.style = "Table Grid"
    perf_table.rows[0].cells[0].text = "연번"
    perf_table.rows[0].cells[1].text = "성과목표 또는 단위과제"
    perf_table.rows[0].cells[2].text = "업무비중(%)"
    perf_table.rows[0].cells[3].text = "주요 실적"

    tasks = form_data.get("task_rows", [])
    for idx, task in enumerate(tasks, start=1):
        row = perf_table.add_row().cells
        row[0].text = str(idx)
        row[1].text = str(task.get("task", ""))
        row[2].text = str(task.get("weight", ""))
        row[3].text = str(task.get("result", ""))

    document.add_paragraph("")
    document.add_paragraph("IV. 평가자 의견 및 종합평가").runs[0].bold = True
    eval_table = document.add_table(rows=3, cols=2)
    eval_table.style = "Table Grid"
    eval_table.rows[0].cells[0].text = "근무실적 우수한 점"
    eval_table.rows[0].cells[1].text = str(form_data.get("strengths_performance", ""))
    eval_table.rows[1].cells[0].text = "직무수행능력 우수한 점"
    eval_table.rows[1].cells[1].text = str(form_data.get("strengths_competency", ""))
    eval_table.rows[2].cells[0].text = "보완할 점"
    eval_table.rows[2].cells[1].text = str(form_data.get("improvements", ""))

    document.add_paragraph("")
    document.add_paragraph(f"평가일: {form_data.get('evaluation_date', '')}")
    document.add_paragraph(f"평가자: {form_data.get('evaluator', '')}")

    buffer = BytesIO()
    document.save(buffer)
    return buffer.getvalue()


def build_cv_ko_docx(form_data: dict[str, Any]) -> bytes:
    """한글 CV(이력서) DOCX를 생성한다."""
    document = Document()
    _set_normal_font(document)

    name_line = document.add_paragraph()
    name_run = name_line.add_run(str(form_data.get("name", "")))
    name_run.bold = True
    name_run.font.size = Pt(18)
    name_line.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

    contact_parts = [
        form_data.get("department", ""),
        form_data.get("position", ""),
        form_data.get("email", ""),
        form_data.get("phone", ""),
    ]
    contact_line = document.add_paragraph(" | ".join(p for p in contact_parts if p))
    contact_line.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
    document.add_paragraph("")

    document.add_paragraph("경력 요약").runs[0].bold = True
    document.add_paragraph(str(form_data.get("summary_ko", "")))

    document.add_paragraph("")
    document.add_paragraph("학력").runs[0].bold = True
    for row in form_data.get("education_rows", []):
        p = document.add_paragraph()
        p.add_run(f"{row.get('period', '')}  ").bold = True
        p.add_run(f"{row.get('school', '')}, {row.get('major', '')}")

    document.add_paragraph("")
    document.add_paragraph("주요 경력").runs[0].bold = True
    for row in form_data.get("experience_rows", []):
        p = document.add_paragraph()
        p.add_run(f"{row.get('period', '')}  ").bold = True
        p.add_run(f"{row.get('organization', '')} - {row.get('role', '')}")
        if row.get("details"):
            document.add_paragraph(f"- {row.get('details')}")

    document.add_paragraph("")
    document.add_paragraph("핵심 역량").runs[0].bold = True
    for skill in str(form_data.get("skills_ko", "")).split(","):
        skill_text = skill.strip()
        if skill_text:
            document.add_paragraph(f"- {skill_text}")

    document.add_paragraph("")
    document.add_paragraph("주요 성과").runs[0].bold = True
    for line in str(form_data.get("achievements_ko", "")).splitlines():
        if line.strip():
            document.add_paragraph(f"- {line.strip()}")

    document.add_paragraph("")
    document.add_paragraph("어학 및 자격").runs[0].bold = True
    document.add_paragraph(str(form_data.get("language_scores", "")))

    buffer = BytesIO()
    document.save(buffer)
    return buffer.getvalue()


def build_cv_en_docx(form_data: dict[str, Any]) -> bytes:
    """영문 CV DOCX를 생성해 바이트로 반환한다."""
    document = Document()
    _set_normal_font(document)

    name_line = document.add_paragraph()
    name_run = name_line.add_run(str(form_data.get("name_en", "")))
    name_run.bold = True
    name_run.font.size = Pt(18)
    name_line.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

    contact_line = document.add_paragraph(
        f"{form_data.get('email', '')} | {form_data.get('phone', '')} | {form_data.get('address_en', '')}"
    )
    contact_line.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
    document.add_paragraph("")

    document.add_paragraph("Professional Summary").runs[0].bold = True
    document.add_paragraph(str(form_data.get("summary_en", "")))

    document.add_paragraph("")
    document.add_paragraph("Education").runs[0].bold = True
    for row in form_data.get("education_rows", []):
        p = document.add_paragraph()
        p.add_run(f"{row.get('period', '')}  ").bold = True
        p.add_run(f"{row.get('school', '')}, {row.get('major', '')}")

    document.add_paragraph("")
    document.add_paragraph("Professional Experience").runs[0].bold = True
    for row in form_data.get("experience_rows", []):
        p = document.add_paragraph()
        p.add_run(f"{row.get('period', '')}  ").bold = True
        p.add_run(f"{row.get('organization', '')} - {row.get('role', '')}")
        if row.get("details"):
            document.add_paragraph(f"- {row.get('details')}")

    document.add_paragraph("")
    document.add_paragraph("Key Skills").runs[0].bold = True
    for skill in str(form_data.get("skills_en", "")).split(","):
        skill_text = skill.strip()
        if skill_text:
            document.add_paragraph(f"- {skill_text}")

    document.add_paragraph("")
    document.add_paragraph("Public Service Achievements").runs[0].bold = True
    for line in str(form_data.get("achievements_en", "")).splitlines():
        if line.strip():
            document.add_paragraph(f"- {line.strip()}")

    document.add_paragraph("")
    document.add_paragraph("Language & Test Scores").runs[0].bold = True
    document.add_paragraph(str(form_data.get("language_scores", "")))

    buffer = BytesIO()
    document.save(buffer)
    return buffer.getvalue()
