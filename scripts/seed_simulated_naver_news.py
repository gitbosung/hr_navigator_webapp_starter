from __future__ import annotations

import datetime as dt
import os
import uuid

from dotenv import load_dotenv
from supabase import create_client


def main() -> None:
    load_dotenv()
    supabase_url = os.getenv("SUPABASE_URL", "")
    supabase_key = os.getenv("SUPABASE_ANON_KEY", "")
    if not supabase_url or not supabase_key:
        raise RuntimeError("SUPABASE_URL 또는 SUPABASE_ANON_KEY가 없습니다.")

    client = create_client(supabase_url, supabase_key)
    targets = ["김의택", "성지현", "최인철"]
    employees = client.table("employees").select("id,name,department,position").execute().data or []
    employee_map = {row["name"]: row for row in employees if row.get("name") in targets}

    templates = {
        "성지현": [
            ("재정경제부 종합정책과, 물가 점검회의 결과 브리핑", "부처 합동 점검 결과와 향후 대응 방향을 정리해 발표했다."),
            ("종합정책과 성지현 사무관, 정책조정 협의체 운영", "관계부처 협의체를 통해 정책 문안 정합성과 일정 관리를 주도했다."),
            ("재정경제부 성지현 사무관, 경제현안 대응 메시지 정비", "현안 이슈에 대한 대외 메시지와 질의응답 포인트를 재정비했다."),
        ],
        "최인철": [
            ("재정경제부 최인철 사무관, 공급망 대응 실무 점검", "핵심 품목 수급 상황을 점검하고 리스크 대응 체계를 보완했다."),
            ("최인철 사무관, 공급망 대응담당관실 협업 성과 공유", "부처 간 데이터 공유체계를 개선해 의사결정 속도를 높였다."),
            ("재정경제부 공급망 대응 브리핑, 최인철 사무관 참여", "수급 불안 품목 중심의 선제 대응 계획을 설명했다."),
        ],
        "김의택": [
            ("재정경제부 혁신정책담당관실, 김의택 과장 인터뷰", "조직 혁신 과제와 실행 로드맵에 대해 설명했다."),
            ("김의택 과장, 재정경제부 혁신정책 추진 방향 발표", "업무 프로세스 개선과 정책 실행력 강화를 위한 핵심 과제를 제시했다."),
            ("재정경제부 기획조정실, 혁신정책 성과 점검회의 개최", "김의택 과장이 성과지표 운영 현황과 향후 계획을 공유했다."),
        ],
    }

    inserted = 0
    today = dt.date.today()

    for name, items in templates.items():
        employee = employee_map.get(name)
        if not employee:
            continue
        employee_id = employee["id"]
        position = str(employee.get("position", ""))

        for idx, (title, summary) in enumerate(items, start=1):
            published_at = (today - dt.timedelta(days=idx * 11)).isoformat()
            fake_url = (
                "https://news.naver.com/main/read.naver?mode=LSD&mid=sec"
                f"&oid=001&aid={str(uuid.uuid4().int)[:10]}"
            )
            payload = {
                "id": str(uuid.uuid4()),
                "employee_id": employee_id,
                "source_name": "네이버 뉴스(시뮬레이션)",
                "title": title,
                "url": fake_url,
                "published_at": published_at,
                "summary": summary,
                "raw_payload": {
                    "candidate_reason": "보도자료 기반으로 생성한 네이버 뉴스 시연용 후보",
                    "simulation": True,
                    "query": f"{name} {position} 재정경제부",
                },
                "is_reviewed": False,
                "is_selected": False,
            }
            client.table("external_news_items").insert(payload).execute()
            inserted += 1

    print(f"inserted_simulated_news_items={inserted}")


if __name__ == "__main__":
    main()
