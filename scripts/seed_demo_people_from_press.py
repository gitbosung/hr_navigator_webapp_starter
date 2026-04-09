from __future__ import annotations

import os
import re
import uuid
from datetime import date
from typing import Any

from dotenv import load_dotenv
from postgrest.exceptions import APIError
from supabase import create_client

NAMESPACE = uuid.UUID("f959ea9f-c248-43ab-ba9d-f3f225f6124f")
TARGET_NAMES = ["최인철", "성지현", "김의택"]


def stable_uuid(kind: str, raw_id: str) -> str:
    return str(uuid.uuid5(NAMESPACE, f"{kind}:{raw_id}"))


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
            missing_col_match = re.search(r"Could not find the '([^']+)' column", text)
            if missing_col_match:
                missing_col = missing_col_match.group(1)
                for row in payload:
                    row.pop(missing_col, None)
                print(f"[{table}] schema 미보유 컬럼 제거: {missing_col}")
                continue
            raise


def top_tags_from_titles(titles: list[str]) -> list[str]:
    seed_tags = ["보도자료", "정책조정", "대외협업", "문서작성", "이슈대응"]
    if any("물가" in t for t in titles):
        seed_tags[1] = "물가정책"
    if any("회의" in t for t in titles):
        seed_tags[2] = "회의운영"
    if any("점검" in t for t in titles):
        seed_tags[4] = "현안점검"
    return seed_tags[:5]


def build_analysis_payload(employee_id: str, name: str, item_count: int, dept: str) -> dict[str, Any]:
    scale = min(5.0, 3.4 + min(item_count, 20) * 0.06)
    radar_scores = {
        "정책기획": round(min(5.0, scale + 0.2), 1),
        "분석력": round(min(5.0, scale), 1),
        "협업": round(min(5.0, scale + 0.3), 1),
        "커뮤니케이션": round(min(5.0, scale + 0.4), 1),
        "실행력": round(min(5.0, scale + 0.1), 1),
    }
    return {
        "id": stable_uuid("analysis", employee_id),
        "employee_id": employee_id,
        "analyzed_at": date.today().isoformat(),
        "top_strengths": ["정책 커뮤니케이션", "부처 협업", "문서화"],
        "insight": f"{name} 님은 {dept} 업무 맥락에서 대외 메시지 정리와 실행 조정 역량이 두드러집니다.",
        "radar_scores": radar_scores,
        "scores": radar_scores,
    }


def build_recommendations(employee_id: str, dept: str) -> list[dict[str, Any]]:
    rows = [
        ("보직", f"{dept} 이슈조정 PM", "보도자료 기반 대외 메시지 정리 경험을 정책조정 역할로 확장"),
        ("교육", "정책 커뮤니케이션 심화과정", "브리핑/질의응답 품질을 높이기 위한 실무형 훈련"),
        ("유학/파견", "국제정책 파견(단기)", "대외 커뮤니케이션 경험을 국제 협력 맥락으로 전환"),
    ]
    payload: list[dict[str, Any]] = []
    for category, title, reason in rows:
        rec_id = stable_uuid("recommendation", f"{employee_id}:{category}:{title}")
        payload.append(
            {
                "id": rec_id,
                "employee_id": employee_id,
                "category": category,
                "type": category,
                "title": title,
                "reason": reason,
                "description": reason,
            }
        )
    return payload


def main() -> None:
    load_dotenv()
    supabase_url = os.getenv("SUPABASE_URL", "")
    supabase_key = os.getenv("SUPABASE_ANON_KEY", "")
    if not supabase_url or not supabase_key:
        raise RuntimeError("SUPABASE_URL 또는 SUPABASE_ANON_KEY가 없습니다.")
    client = create_client(supabase_url, supabase_key)

    employees = client.table("employees").select("id,name,department,position").execute().data or []
    employee_by_name = {row.get("name"): row for row in employees if row.get("name")}
    missing_names = [name for name in TARGET_NAMES if name not in employee_by_name]
    if missing_names:
        raise RuntimeError(f"employees에 없는 이름: {missing_names}")

    external_rows = (
        client.table("external_news_items")
        .select("id,employee_id,title,summary,published_at,source_name,raw_payload")
        .eq("source_name", "보도자료 DB")
        .execute()
        .data
        or []
    )
    news_by_name: dict[str, list[dict[str, Any]]] = {name: [] for name in TARGET_NAMES}
    employee_id_to_name = {row["id"]: row["name"] for row in employees if row.get("id") and row.get("name")}

    for row in external_rows:
        raw_name = (row.get("raw_payload") or {}).get("name_from_excel")
        name = raw_name or employee_id_to_name.get(row.get("employee_id"))
        if name in news_by_name:
            news_by_name[name].append(row)

    career_payload: list[dict[str, Any]] = []
    employee_payload: list[dict[str, Any]] = []
    tags_payload: list[dict[str, Any]] = []
    analysis_payload: list[dict[str, Any]] = []
    recommendations_payload: list[dict[str, Any]] = []

    for name in TARGET_NAMES:
        employee = employee_by_name[name]
        employee_id = employee["id"]
        items = sorted(news_by_name.get(name, []), key=lambda x: x.get("published_at", ""), reverse=True)
        if not items:
            print(f"[WARN] {name}: 보도자료 DB 항목 없음")
            continue

        latest = items[0]
        latest_dept = employee.get("department") or "정책부서"
        latest_pos = employee.get("position") or "사무관"

        employee_payload.append(
            {
                "id": employee_id,
                "name": name,
                "department": latest_dept,
                "position": latest_pos,
                "division": latest_dept,
                "headline": f"{latest_dept}에서 대외 메시지 정리와 정책 문서화를 수행하는 실무형 인재",
                "summary": f"{name} 관련 보도자료 기반 시연 프로필",
                "ai_status": "ready",
            }
        )

        for item in items[:10]:
            title = item.get("title", "")
            event_id = stable_uuid("career_event_from_press", str(item.get("id")))
            career_payload.append(
                {
                    "id": event_id,
                    "employee_id": employee_id,
                    "start_date": item.get("published_at"),
                    "end_date": item.get("published_at"),
                    "department": latest_dept,
                    "title": title,
                    "description": item.get("summary", ""),
                    "keywords": ["보도자료", "자동수집", latest_dept],
                    "source_type": "external_news",
                    "source_label": item.get("source_name", "보도자료 DB"),
                    "user_confirmed": True,
                }
            )

        tags = top_tags_from_titles([str(item.get("title", "")) for item in items[:10]])
        for idx, tag in enumerate(tags):
            tags_payload.append(
                {
                    "id": stable_uuid("employee_tag", f"{employee_id}:{idx}:{tag}"),
                    "employee_id": employee_id,
                    "tag_name": tag,
                    "tag": tag,
                }
            )

        analysis_payload.append(build_analysis_payload(employee_id, name, len(items), latest_dept))
        recommendations_payload.extend(build_recommendations(employee_id, latest_dept))

    if employee_payload:
        adaptive_upsert(client, "employees", employee_payload, on_conflict="id")
    if career_payload:
        adaptive_upsert(client, "career_events", career_payload, on_conflict="id")
    if tags_payload:
        adaptive_upsert(client, "employee_tags", tags_payload, on_conflict="id")
    if analysis_payload:
        adaptive_upsert(client, "analysis_results", analysis_payload, on_conflict="id")
    if recommendations_payload:
        adaptive_upsert(client, "recommendations", recommendations_payload, on_conflict="id")

    print("데모 인원 시드 완료")
    print(f"employees_upserted={len(employee_payload)}")
    print(f"career_events_upserted={len(career_payload)}")
    print(f"employee_tags_upserted={len(tags_payload)}")
    print(f"analysis_results_upserted={len(analysis_payload)}")
    print(f"recommendations_upserted={len(recommendations_payload)}")


if __name__ == "__main__":
    main()
