from __future__ import annotations

import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from supabase import create_client

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from utils.org_loader import infer_employee_org_assignment, load_org_rows  # noqa: E402


def main() -> None:
    load_dotenv()
    supabase_url = os.getenv("SUPABASE_URL", "")
    supabase_key = os.getenv("SUPABASE_ANON_KEY", "")
    if not supabase_url or not supabase_key:
        raise RuntimeError("SUPABASE_URL 또는 SUPABASE_ANON_KEY가 비어 있습니다.")

    org_rows = load_org_rows()
    if not org_rows:
        raise RuntimeError("직제 CSV를 읽지 못했습니다.")

    client = create_client(supabase_url, supabase_key)
    employees = client.table("employees").select("*").execute().data or []

    updated = 0
    for employee in employees:
        assignment = infer_employee_org_assignment(employee, org_rows)
        unit = assignment.get("unit", "").strip()
        team = assignment.get("team", "").strip()
        if not unit:
            continue

        payload = {"department": unit}
        if team:
            payload["division"] = team

        client.table("employees").update(payload).eq("id", employee["id"]).execute()
        updated += 1

    print("직제 CSV 기반 employees 소속 동기화 완료")
    print(f"updated={updated}")


if __name__ == "__main__":
    main()
