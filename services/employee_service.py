from __future__ import annotations

import logging
import uuid
from datetime import date
from typing import Any

import streamlit as st

from services.supabase_client import get_supabase_client, is_supabase_enabled
from utils.constants import today_iso
from utils.mock_loader import bootstrap_mock_data

logger = logging.getLogger(__name__)


def _db() -> dict[str, list[dict[str, Any]]]:
    """세션 내 mock DB 인스턴스를 반환한다."""
    bootstrap_mock_data()
    return st.session_state.mock_db


def _normalize_employee_row(row: dict[str, Any]) -> dict[str, Any]:
    """Supabase 스키마 차이를 흡수해 필드 이름을 통일한다."""
    normalized = dict(row)
    if not normalized.get("headline"):
        normalized["headline"] = normalized.get("summary", "")
    if not normalized.get("department"):
        normalized["department"] = normalized.get("division", "")
    return normalized


def get_employees() -> list[dict[str, Any]]:
    """전체 직원 목록을 반환한다. Supabase 실패 시 mock 데이터로 fallback."""
    if is_supabase_enabled():
        client = get_supabase_client()
        if client is not None:
            try:
                rows = client.table("employees").select("*").order("name").execute().data or []
                return [_normalize_employee_row(row) for row in rows]
            except Exception:
                logger.exception("employees 조회 실패 — mock fallback")
    return [_normalize_employee_row(row) for row in _db()["employees"]]


def get_employee_tags(employee_id: str) -> list[str]:
    """직원의 태그 목록을 반환한다."""
    if is_supabase_enabled():
        client = get_supabase_client()
        if client is not None:
            try:
                rows = (
                    client.table("employee_tags")
                    .select("*")
                    .eq("employee_id", employee_id)
                    .execute()
                    .data
                    or []
                )
                tags: list[str] = []
                for row in rows:
                    tag = row.get("tag_name") or row.get("tag")
                    if tag:
                        tags.append(tag)
                return tags
            except Exception:
                logger.exception("employee_tags 조회 실패 — mock fallback")
    rows = [row for row in _db()["employee_tags"] if row["employee_id"] == employee_id]
    return [row["tag_name"] for row in rows]


def get_career_events(employee_id: str) -> list[dict[str, Any]]:
    """직원의 경력 이벤트를 최신순으로 반환한다."""
    if is_supabase_enabled():
        client = get_supabase_client()
        if client is not None:
            try:
                return (
                    client.table("career_events")
                    .select("*")
                    .eq("employee_id", employee_id)
                    .order("start_date", desc=True)
                    .execute()
                    .data
                    or []
                )
            except Exception:
                logger.exception("career_events 조회 실패 — mock fallback")
    rows = [row for row in _db()["career_events"] if row["employee_id"] == employee_id]
    return sorted(rows, key=lambda row: row.get("start_date", ""), reverse=True)


def add_career_event(employee_id: str, payload: dict[str, Any]) -> dict[str, Any]:
    """새 경력 이벤트를 저장하고 저장된 레코드를 반환한다."""
    event = {
        "employee_id": employee_id,
        "id": str(uuid.uuid4()),
        "source_type": "manual",
        "source_label": "이력 입력 어시스턴트",
        "user_confirmed": True,
        **payload,
    }
    if is_supabase_enabled():
        client = get_supabase_client()
        if client is not None:
            try:
                # Keep Supabase insert payload aligned to MVP schema fields.
                supabase_event = {
                    "id": event.get("id"),
                    "employee_id": event.get("employee_id"),
                    "start_date": event.get("start_date"),
                    "end_date": event.get("end_date"),
                    "department": event.get("department"),
                    "title": event.get("title"),
                    "description": event.get("description"),
                    "keywords": event.get("keywords", []),
                    "source_type": event.get("source_type", "manual"),
                    "source_label": event.get("source_label", "이력 입력 어시스턴트"),
                    "user_confirmed": event.get("user_confirmed", True),
                }
                return client.table("career_events").insert(supabase_event).execute().data[0]
            except Exception:
                logger.exception("career_events 저장 실패 — mock fallback")
    _db()["career_events"].append(event)
    return event


def add_career_note(
    employee_id: str,
    career_event_id: str | None,
    note_type: str,
    content: str,
) -> dict[str, Any]:
    """경력 메모를 저장하고 저장된 레코드를 반환한다."""
    note = {
        "id": str(uuid.uuid4()),
        "employee_id": employee_id,
        "career_event_id": career_event_id,
        "note_type": note_type,
        "content": content,
        "created_at": today_iso(),
    }
    if is_supabase_enabled():
        client = get_supabase_client()
        if client is not None:
            try:
                return client.table("career_notes").insert(note).execute().data[0]
            except Exception:
                logger.exception("career_notes 저장 실패 — mock fallback")
    _db()["career_notes"].append(note)
    return note


def get_career_notes(employee_id: str) -> list[dict[str, Any]]:
    """직원의 경력 메모를 최신순으로 반환한다."""
    if is_supabase_enabled():
        client = get_supabase_client()
        if client is not None:
            try:
                return (
                    client.table("career_notes")
                    .select("*")
                    .eq("employee_id", employee_id)
                    .order("created_at", desc=True)
                    .execute()
                    .data
                    or []
                )
            except Exception:
                logger.exception("career_notes 조회 실패 — mock fallback")
    rows = [row for row in _db()["career_notes"] if row["employee_id"] == employee_id]
    return sorted(rows, key=lambda row: row.get("created_at", date.min.isoformat()), reverse=True)
