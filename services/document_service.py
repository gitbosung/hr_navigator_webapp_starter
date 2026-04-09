from __future__ import annotations

import logging
import uuid
from datetime import datetime
from typing import Any

import streamlit as st

from services.employee_service import get_career_notes
from services.supabase_client import get_supabase_client, is_supabase_enabled
from utils.constants import DOC_KIND_LABELS
from utils.mock_loader import bootstrap_mock_data

logger = logging.getLogger(__name__)


def _db() -> dict[str, list[dict[str, Any]]]:
    bootstrap_mock_data()
    return st.session_state.mock_db


def generate_document_draft(
    employee: dict[str, Any],
    events: list[dict[str, Any]],
    notes: list[dict[str, Any]],
    doc_kind: str,
    style: str,
) -> dict[str, str]:
    title = DOC_KIND_LABELS.get(doc_kind, "문서 초안")
    name = employee.get("name", "이름 없음")
    department = employee.get("department", "소속 없음")

    event_lines = []
    for row in events:
        event_lines.append(
            f"- [{row.get('start_date', '-')}] {row.get('title', '-')}: {row.get('description', '')}"
        )
    note_lines = [f"- {note.get('note_type', '메모')}: {note.get('content', '')}" for note in notes]

    base = [
        f"# {title}",
        "",
        f"- 대상자: {name} ({department})",
        f"- 생성시각: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        f"- 문체옵션: {style}",
        "",
    ]

    if doc_kind == "gongjeok":
        sections = [
            "## 공적 요지",
            f"{name}은(는) 주요 정책 과제에서 실무 조정과 실행을 안정적으로 수행했습니다.",
            "",
            "## 주요 공적 사항",
            *event_lines[:5],
            "",
            "## 기대효과 및 기여 내용",
            "업무 연속성, 협업 생산성, 대외 대응 품질 향상에 기여한 것으로 판단됩니다.",
        ]
    elif doc_kind == "evaluation":
        sections = [
            "## 기간",
            ", ".join(
                [f"{event.get('start_date', '-')}" for event in events[:3]]
            )
            or "-",
            "",
            "## 주요 업무",
            *event_lines[:5],
            "",
            "## 성과",
            *(note_lines[:5] or ["- 성과 메모가 없어 업무이력 기반으로 요약했습니다."]),
            "",
            "## 보완점 / 향후 계획",
            "고난도 과제 리딩 경험 확대 및 데이터 기반 정책검토 역량을 추가 강화합니다.",
        ]
    elif doc_kind == "cv_en":
        sections = [
            "## Profile",
            f"{name} is a public officer with structured policy execution experience in {department}.",
            "",
            "## Career Highlights",
            *[line.replace("- [", "- (").replace("]:", ")") for line in event_lines[:5]],
            "",
            "## Core Competencies",
            "- Policy planning",
            "- Stakeholder communication",
            "- Documentation and reporting",
        ]
    else:
        sections = [
            "## 기본 프로필",
            f"{name} / {department}",
            "",
            "## 경력 요약",
            *event_lines[:5],
            "",
            "## 핵심 역량",
            "- 정책기획",
            "- 협업 조정",
            "- 보고자료 작성",
        ]

    content = "\n".join(base + sections)
    return {"title": title, "content": content}


def save_generated_document(
    employee_id: str,
    doc_kind: str,
    title: str,
    content: str,
    source_event_ids: list[str],
    metadata: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """생성된 문서를 Supabase 또는 mock DB에 저장한다."""
    payload = {
        "id": f"doc_{uuid.uuid4().hex[:8]}",
        "employee_id": employee_id,
        "doc_kind": doc_kind,
        "title": title,
        "content": content,
        "source_event_ids": source_event_ids,
        "metadata": metadata or {},
        "created_at": datetime.now().isoformat(timespec="seconds"),
    }
    if is_supabase_enabled():
        client = get_supabase_client()
        if client is not None:
            try:
                return client.table("generated_documents").insert(payload).execute().data[0]
            except Exception:
                logger.exception("generated_documents 저장 실패 — mock fallback")

    _db()["generated_documents"].append(payload)
    return payload


def get_latest_generated_documents(employee_id: str) -> list[dict[str, Any]]:
    """최근 생성된 문서 최대 5건을 반환한다."""
    if is_supabase_enabled():
        client = get_supabase_client()
        if client is not None:
            try:
                return (
                    client.table("generated_documents")
                    .select("*")
                    .eq("employee_id", employee_id)
                    .order("created_at", desc=True)
                    .limit(5)
                    .execute()
                    .data
                    or []
                )
            except Exception:
                logger.exception("generated_documents 조회 실패 — mock fallback")
    rows = [row for row in _db()["generated_documents"] if row["employee_id"] == employee_id]
    return sorted(rows, key=lambda row: row.get("created_at", ""), reverse=True)[:5]


def get_notes_for_document(employee_id: str) -> list[dict[str, Any]]:
    """문서 생성에 사용할 경력 메모를 반환한다."""
    return get_career_notes(employee_id)
