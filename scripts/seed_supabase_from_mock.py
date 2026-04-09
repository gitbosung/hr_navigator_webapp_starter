from __future__ import annotations

import os
import re
import sys
import uuid
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from postgrest.exceptions import APIError
from supabase import create_client

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from utils.mock_loader import MOCK_DATA


NAMESPACE = uuid.UUID("0f194bff-4288-4f06-ae1d-7f2a2ef5f001")
ALIASES = {
    "employee_tags": {"tag": "tag_name"},
    "analysis_results": {"scores": "radar_scores"},
    "recommendations": {"type": "category", "description": "reason"},
}


def stable_uuid(kind: str, raw_id: str) -> str:
    return str(uuid.uuid5(NAMESPACE, f"{kind}:{raw_id}"))


def to_jsonable(value: Any) -> Any:
    if isinstance(value, dict):
        return {key: to_jsonable(val) for key, val in value.items()}
    if isinstance(value, list):
        return [to_jsonable(item) for item in value]
    return value


def adaptive_upsert(
    client: Any,
    table: str,
    rows: list[dict[str, Any]],
    on_conflict: str | None = None,
) -> None:
    payload = [dict(row) for row in rows]
    while True:
        try:
            if on_conflict:
                client.table(table).upsert(payload, on_conflict=on_conflict).execute()
            else:
                client.table(table).upsert(payload).execute()
            return
        except APIError as exc:
            text = str(exc)
            match = re.search(r"Could not find the '([^']+)' column", text)
            if not match:
                null_match = re.search(r'null value in column "([^"]+)"', text)
                if null_match:
                    required_col = null_match.group(1)
                    alias_source = ALIASES.get(table, {}).get(required_col)
                    if alias_source:
                        for row in payload:
                            if row.get(required_col) is None and row.get(alias_source) is not None:
                                row[required_col] = row.get(alias_source)
                        print(f"[{table}] 필수 컬럼 보정: {required_col} <= {alias_source}")
                        continue
                raise
            missing_col = match.group(1)
            for row in payload:
                row.pop(missing_col, None)
            print(f"[{table}] schema에 없는 컬럼 제거: {missing_col}")


def main() -> None:
    load_dotenv()
    supabase_url = os.getenv("SUPABASE_URL", "")
    supabase_key = os.getenv("SUPABASE_ANON_KEY", "")
    if not supabase_url or not supabase_key:
        raise RuntimeError("SUPABASE_URL 또는 SUPABASE_ANON_KEY가 비어 있습니다.")

    client = create_client(supabase_url, supabase_key)

    employee_id_map: dict[str, str] = {}
    event_id_map: dict[str, str] = {}

    employees_payload = []
    for row in MOCK_DATA["employees"]:
        new_id = stable_uuid("employee", row["id"])
        employee_id_map[row["id"]] = new_id
        employees_payload.append(
            {
                "id": new_id,
                "name": row.get("name"),
                "department": row.get("department"),
                "position": row.get("position"),
                "headline": row.get("headline"),
                "profile_image_url": row.get("profile_image_url", ""),
            }
        )

    adaptive_upsert(client, "employees", employees_payload, on_conflict="id")

    tags_payload = []
    for row in MOCK_DATA["employee_tags"]:
        tags_payload.append(
            {
                "employee_id": employee_id_map[row["employee_id"]],
                "tag_name": row.get("tag_name"),
                "tag": row.get("tag_name"),
            }
        )
    adaptive_upsert(client, "employee_tags", tags_payload)

    career_payload = []
    for row in MOCK_DATA["career_events"]:
        new_id = stable_uuid("career_event", row["id"])
        event_id_map[row["id"]] = new_id
        career_payload.append(
            {
                "id": new_id,
                "employee_id": employee_id_map[row["employee_id"]],
                "start_date": row.get("start_date"),
                "end_date": row.get("end_date"),
                "department": row.get("department"),
                "title": row.get("title"),
                "description": row.get("description"),
                "keywords": row.get("keywords", []),
                "source_type": row.get("source_type", "manual"),
                "source_label": row.get("source_label", "이력 입력 어시스턴트"),
                "user_confirmed": row.get("user_confirmed", True),
            }
        )
    adaptive_upsert(client, "career_events", career_payload, on_conflict="id")

    analysis_payload = []
    for row in MOCK_DATA["analysis_results"]:
        analysis_payload.append(
            {
                "id": stable_uuid("analysis", row["id"]),
                "employee_id": employee_id_map[row["employee_id"]],
                "analyzed_at": row.get("analyzed_at"),
                "top_strengths": row.get("top_strengths", []),
                "insight": row.get("insight", ""),
                "radar_scores": to_jsonable(row.get("radar_scores", {})),
                "scores": to_jsonable(row.get("radar_scores", {})),
            }
        )
    adaptive_upsert(client, "analysis_results", analysis_payload, on_conflict="id")

    recommendations_payload = []
    for row in MOCK_DATA["recommendations"]:
        recommendations_payload.append(
            {
                "id": stable_uuid("recommendation", row["id"]),
                "employee_id": employee_id_map[row["employee_id"]],
                "category": row.get("category"),
                "type": row.get("category"),
                "title": row.get("title"),
                "reason": row.get("reason", ""),
                "description": row.get("reason", ""),
            }
        )
    adaptive_upsert(client, "recommendations", recommendations_payload, on_conflict="id")

    notes_payload = []
    for row in MOCK_DATA["career_notes"]:
        notes_payload.append(
            {
                "id": stable_uuid("career_note", row["id"]),
                "employee_id": employee_id_map[row["employee_id"]],
                "career_event_id": event_id_map.get(row.get("career_event_id", "")),
                "note_type": row.get("note_type"),
                "content": row.get("content", ""),
            }
        )
    adaptive_upsert(client, "career_notes", notes_payload, on_conflict="id")

    external_payload = []
    for row in MOCK_DATA["external_news_items"]:
        external_payload.append(
            {
                "id": stable_uuid("external_news", row["id"]),
                "employee_id": employee_id_map[row["employee_id"]],
                "source_name": row.get("source_name"),
                "title": row.get("title"),
                "url": row.get("url", ""),
                "published_at": row.get("published_at"),
                "summary": row.get("summary", ""),
                "raw_payload": to_jsonable(row.get("raw_payload", {})),
                "is_reviewed": row.get("is_reviewed", False),
                "is_selected": row.get("is_selected", False),
            }
        )
    adaptive_upsert(client, "external_news_items", external_payload, on_conflict="id")

    print("Supabase 시드 업로드 완료")
    print(f"employees={len(employees_payload)}")
    print(f"career_events={len(career_payload)}")
    print(f"analysis_results={len(analysis_payload)}")
    print(f"recommendations={len(recommendations_payload)}")
    print(f"career_notes={len(notes_payload)}")
    print(f"external_news_items={len(external_payload)}")


if __name__ == "__main__":
    main()
