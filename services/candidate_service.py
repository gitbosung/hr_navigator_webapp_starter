from __future__ import annotations

import logging
import uuid
from typing import Any

import streamlit as st

from services.employee_service import add_career_event
from services.supabase_client import get_supabase_client, is_supabase_enabled
from utils.mock_loader import bootstrap_mock_data

logger = logging.getLogger(__name__)


def _db() -> dict[str, list[dict[str, Any]]]:
    bootstrap_mock_data()
    return st.session_state.mock_db


def get_candidates(employee_id: str) -> list[dict[str, Any]]:
    """직원에 연결된 자동수집 후보(뉴스/보도자료)를 반환한다."""
    if is_supabase_enabled():
        client = get_supabase_client()
        if client is not None:
            try:
                return (
                    client.table("external_news_items")
                    .select("*")
                    .eq("employee_id", employee_id)
                    .order("published_at", desc=True)
                    .execute()
                    .data
                    or []
                )
            except Exception:
                logger.exception("external_news_items 조회 실패 — mock fallback")
    rows = [row for row in _db()["external_news_items"] if row["employee_id"] == employee_id]
    return sorted(rows, key=lambda row: row.get("published_at", ""), reverse=True)


def mark_candidate(item_id: str, is_selected: bool | None = None, is_reviewed: bool = True) -> None:
    """후보 항목의 검토/선택 상태를 갱신한다."""
    if is_supabase_enabled():
        client = get_supabase_client()
        if client is not None:
            payload = {"is_reviewed": is_reviewed}
            if is_selected is not None:
                payload["is_selected"] = is_selected
            try:
                client.table("external_news_items").update(payload).eq("id", item_id).execute()
                return
            except Exception:
                logger.exception("external_news_items 상태 갱신 실패 — mock fallback")

    rows = _db()["external_news_items"]
    for row in rows:
        if row["id"] == item_id:
            row["is_reviewed"] = is_reviewed
            if is_selected is not None:
                row["is_selected"] = is_selected
            break


def update_candidate_item(
    item_id: str,
    *,
    title: str | None = None,
    summary: str | None = None,
    source_name: str | None = None,
    published_at: str | None = None,
) -> None:
    payload: dict[str, Any] = {}
    if title is not None:
        payload["title"] = title
    if summary is not None:
        payload["summary"] = summary
    if source_name is not None:
        payload["source_name"] = source_name
    if published_at is not None:
        payload["published_at"] = published_at
    if not payload:
        return

    if is_supabase_enabled():
        client = get_supabase_client()
        if client is not None:
            try:
                client.table("external_news_items").update(payload).eq("id", item_id).execute()
            except Exception:
                logger.exception("external_news_items 수정 실패 — mock fallback")

    rows = _db()["external_news_items"]
    for row in rows:
        if row["id"] == item_id:
            row.update(payload)
            break


def apply_candidate_to_career(employee_id: str, item: dict[str, Any]) -> dict[str, Any]:
    """자동수집 후보를 경력 이벤트로 변환해 저장한다."""
    event = add_career_event(
        employee_id,
        {
            "start_date": item.get("published_at"),
            "end_date": item.get("published_at"),
            "department": item.get("source_name", "외부자료"),
            "title": item.get("title", "후보 반영 업무"),
            "description": item.get("summary", ""),
            "keywords": ["자동수집", "후보반영"],
            "task_type": "기타",
            "role_type": "지원",
            "source_type": "external_news",
            "source_label": item.get("source_name", "자동수집"),
            "user_confirmed": True,
        },
    )
    mark_candidate(item["id"], is_selected=True, is_reviewed=True)
    return event


def save_candidate_reason(  # noqa: PLR0913
    employee_id: str,
    source_name: str,
    title: str,
    summary: str,
    published_at: str,
    candidate_reason: str,
    url: str = "",
) -> dict[str, Any]:
    """후보 판단 이유와 함께 자동수집 항목을 저장한다."""
    payload = {
        "id": f"news_{uuid.uuid4().hex[:8]}",
        "employee_id": employee_id,
        "source_name": source_name,
        "title": title,
        "url": url,
        "published_at": published_at,
        "summary": summary,
        "raw_payload": {"candidate_reason": candidate_reason},
        "is_reviewed": False,
        "is_selected": False,
    }
    if is_supabase_enabled():
        client = get_supabase_client()
        if client is not None:
            try:
                return client.table("external_news_items").insert(payload).execute().data[0]
            except Exception:
                logger.exception("external_news_items 저장 실패 — mock fallback")
    _db()["external_news_items"].append(payload)
    return payload
