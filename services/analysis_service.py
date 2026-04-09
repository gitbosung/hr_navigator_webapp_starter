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


def get_latest_analysis_result(employee_id: str) -> dict[str, Any]:
    """직원의 가장 최근 AI 강점 분석 결과를 반환한다."""
    if is_supabase_enabled():
        client = get_supabase_client()
        if client is not None:
            try:
                try:
                    rows = (
                        client.table("analysis_results")
                        .select("*")
                        .eq("employee_id", employee_id)
                        .order("analyzed_at", desc=True)
                        .limit(1)
                        .execute()
                        .data
                        or []
                    )
                except Exception:
                    # Some schemas use created_at instead of analyzed_at.
                    rows = (
                        client.table("analysis_results")
                        .select("*")
                        .eq("employee_id", employee_id)
                        .limit(20)
                        .execute()
                        .data
                        or []
                    )
                if rows:
                    if len(rows) > 1:
                        rows = sorted(
                            rows,
                            key=lambda row: row.get("analyzed_at") or row.get("created_at") or "",
                            reverse=True,
                        )
                    result = rows[0]
                    if "radar_scores" not in result and "scores" in result:
                        result["radar_scores"] = result.get("scores", {})
                    if "analyzed_at" not in result and "created_at" in result:
                        result["analyzed_at"] = result.get("created_at")
                    return result
            except Exception:
                logger.exception("analysis_results 조회 실패 — mock fallback")

    rows = [row for row in _db()["analysis_results"] if row["employee_id"] == employee_id]
    rows = sorted(rows, key=lambda row: row.get("analyzed_at", ""), reverse=True)
    result = rows[0] if rows else {}
    if result and "radar_scores" not in result and "scores" in result:
        result["radar_scores"] = result.get("scores", {})
    return result
