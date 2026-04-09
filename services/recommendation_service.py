from __future__ import annotations

import logging
from typing import Any

import streamlit as st

from services.supabase_client import get_supabase_client, is_supabase_enabled
from utils.mock_loader import bootstrap_mock_data

logger = logging.getLogger(__name__)


def _db() -> dict[str, list[dict[str, Any]]]:
    bootstrap_mock_data()
    return st.session_state.mock_db


def _normalize(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    normalized: list[dict[str, Any]] = []
    for row in rows:
        normalized.append(
            {
                **row,
                "category": row.get("category") or row.get("type") or "-",
                "reason": row.get("reason") or row.get("description") or row.get("rationale") or "-",
            }
        )
    return normalized


def get_recommendations(employee_id: str) -> list[dict[str, Any]]:
    """직원의 추천 보직/교육/파견 목록을 반환한다."""
    if is_supabase_enabled():
        client = get_supabase_client()
        if client is not None:
            try:
                rows = (
                    client.table("recommendations")
                    .select("*")
                    .eq("employee_id", employee_id)
                    .limit(3)
                    .execute()
                    .data
                    or []
                )
                return _normalize(rows)
            except Exception:
                logger.exception("recommendations 조회 실패 — mock fallback")
    rows = [row for row in _db()["recommendations"] if row["employee_id"] == employee_id]
    return _normalize(rows[:3])
