from __future__ import annotations

import os
from typing import Any

from dotenv import load_dotenv
from openai import OpenAI
from supabase import create_client

TARGET_NAMES = ["김의택", "성지현", "최인철"]
MODEL_NAME = os.getenv("OPENAI_MODEL", "gpt-4o-mini")


def infer_org_with_gpt(client: OpenAI, department: str, title: str, reason: str) -> str:
    prompt = f"""
아래 정보를 보고 추천 보직에 붙일 '해당 국/실'만 짧게 답해줘.
반드시 한국어로, 괄호 없이, 1개 조직명만.

[현재 소속]
{department}

[추천 보직]
{title}

[추천 사유]
{reason}
""".strip()
    try:
        res = client.chat.completions.create(
            model=MODEL_NAME,
            temperature=0.2,
            messages=[
                {"role": "system", "content": "조직명 한 단어/한 구만 답하라."},
                {"role": "user", "content": prompt},
            ],
        )
        answer = (res.choices[0].message.content or "").strip()
        answer = answer.replace("(", "").replace(")", "")
        return answer or department
    except Exception:
        return department


def main() -> None:
    load_dotenv()
    supabase_url = os.getenv("SUPABASE_URL", "")
    supabase_key = os.getenv("SUPABASE_ANON_KEY", "")
    openai_key = os.getenv("OPENAI_API_KEY", "")
    if not supabase_url or not supabase_key:
        raise RuntimeError("SUPABASE_URL 또는 SUPABASE_ANON_KEY가 없습니다.")
    if not openai_key:
        raise RuntimeError("OPENAI_API_KEY가 없습니다.")

    supabase = create_client(supabase_url, supabase_key)
    llm = OpenAI(api_key=openai_key)

    employees = supabase.table("employees").select("id,name,department").execute().data or []
    employee_by_name = {row.get("name"): row for row in employees if row.get("name") in TARGET_NAMES}

    for name in TARGET_NAMES:
        employee = employee_by_name.get(name)
        if not employee:
            print(f"[SKIP] 직원 없음: {name}")
            continue
        employee_id = employee["id"]
        department = employee.get("department", "")
        rec_rows = (
            supabase.table("recommendations")
            .select("*")
            .eq("employee_id", employee_id)
            .execute()
            .data
            or []
        )
        for row in rec_rows:
            category = row.get("category") or row.get("type") or ""
            if category != "보직":
                continue
            title = str(row.get("title", ""))
            if "(" in title and ")" in title:
                continue
            reason = str(row.get("reason") or row.get("description") or "")
            org = infer_org_with_gpt(llm, department=department, title=title, reason=reason)
            new_title = f"{title} ({org})".strip()
            supabase.table("recommendations").update({"title": new_title}).eq("id", row["id"]).execute()
            print(f"[OK] {name}: {title} -> {new_title}")

    print("추천 보직 괄호 보강 완료")


if __name__ == "__main__":
    main()
