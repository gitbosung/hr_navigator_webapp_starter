from __future__ import annotations

import json
import os
import re
import sys
import uuid
from pathlib import Path
from typing import Any

import pandas as pd
from dotenv import load_dotenv
from postgrest.exceptions import APIError
from supabase import create_client

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

NAMESPACE = uuid.UUID("f4bd9fd2-6493-4528-8648-9704ea1806d1")
REQUIRED_EXCEL_COLUMNS = ["직급", "성함", "소속 부서", "보도자료 일자", "보도자료 제목", "내용 요약 (상세)"]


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

            null_col_match = re.search(r'null value in column "([^"]+)"', text)
            if null_col_match:
                col = null_col_match.group(1)
                raise RuntimeError(
                    f"[{table}] 필수 컬럼 '{col}' 값이 비어 있습니다. "
                    "업로드 전에 기본값 정의가 필요합니다."
                ) from exc
            raise


def assert_no_required_missing(df: pd.DataFrame) -> None:
    missing_columns = [col for col in REQUIRED_EXCEL_COLUMNS if col not in df.columns]
    if missing_columns:
        raise RuntimeError(f"엑셀에 필수 컬럼이 없습니다: {missing_columns}")

    missing_rows: dict[str, int] = {}
    for col in REQUIRED_EXCEL_COLUMNS:
        if col == "보도자료 일자":
            missing_rows[col] = int(df[col].isna().sum())
        else:
            missing_rows[col] = int(df[col].astype(str).str.strip().eq("").sum())
    total_missing = sum(missing_rows.values())
    if total_missing > 0:
        raise RuntimeError(f"필수 컬럼 결측치가 있습니다: {missing_rows}")


def normalize_df(path: Path) -> pd.DataFrame:
    df = pd.read_excel(path)
    df.columns = [str(col).strip() for col in df.columns]
    assert_no_required_missing(df)
    df["보도자료 일자"] = pd.to_datetime(df["보도자료 일자"]).dt.date
    df = df.sort_values("보도자료 일자")
    return df


def fetch_existing_employee_map(client: Any) -> dict[str, dict[str, Any]]:
    rows = client.table("employees").select("id,name").execute().data or []
    result: dict[str, dict[str, Any]] = {}
    for row in rows:
        name = str(row.get("name", "")).strip()
        if name:
            result[name] = row
    return result


def build_employee_upserts(df: pd.DataFrame, existing_by_name: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    payload: list[dict[str, Any]] = []
    for name, group in df.groupby("성함"):
        latest = group.sort_values("보도자료 일자").iloc[-1]
        employee_id = existing_by_name.get(name, {}).get("id") or stable_uuid("employee_name", name)
        department = str(latest["소속 부서"]).strip()
        position = str(latest["직급"]).strip()

        payload.append(
            {
                "id": employee_id,
                "name": name,
                "department": department,
                "position": position,
                # division은 별도 데이터가 없어서 department로 기본 보정
                "division": department,
                "profile_image_url": "",
                "summary": f"{name} 관련 보도자료 기반 시연 데이터",
                "ai_status": "ready",
            }
        )
    return payload


def build_external_news_upserts(
    df: pd.DataFrame, employee_id_by_name: dict[str, str]
) -> list[dict[str, Any]]:
    payload: list[dict[str, Any]] = []
    for _, row in df.iterrows():
        name = str(row["성함"]).strip()
        employee_id = employee_id_by_name[name]
        published_at = row["보도자료 일자"].isoformat()
        title = str(row["보도자료 제목"]).strip()
        summary = str(row["내용 요약 (상세)"]).strip()
        source_name = "보도자료 DB"

        item_id = stable_uuid("press_release_item", f"{name}|{published_at}|{title}")
        payload.append(
            {
                "id": item_id,
                "employee_id": employee_id,
                "source_name": source_name,
                "title": title,
                "url": "",
                "published_at": published_at,
                "summary": summary,
                "raw_payload": {
                    "candidate_reason": "보도자료 DB 자동 업로드 기반 추천 항목",
                    "name_from_excel": name,
                    "position_from_excel": str(row["직급"]).strip(),
                    "department_from_excel": str(row["소속 부서"]).strip(),
                },
                "is_reviewed": False,
                "is_selected": False,
            }
        )
    return payload


def main() -> None:
    load_dotenv()
    supabase_url = os.getenv("SUPABASE_URL", "")
    supabase_key = os.getenv("SUPABASE_ANON_KEY", "")
    if not supabase_url or not supabase_key:
        raise RuntimeError("SUPABASE_URL 또는 SUPABASE_ANON_KEY가 없습니다.")

    excel_path = ROOT_DIR / "보도자료 데이터 베이스 추가용.xlsx"
    if not excel_path.exists():
        raise RuntimeError(f"엑셀 파일이 없습니다: {excel_path}")

    df = normalize_df(excel_path)
    client = create_client(supabase_url, supabase_key)

    existing_by_name = fetch_existing_employee_map(client)
    employee_payload = build_employee_upserts(df, existing_by_name)
    adaptive_upsert(client, "employees", employee_payload, on_conflict="id")

    # upsert 후 최종 employee_id 매핑 재조회 (id를 source of truth로 사용)
    refreshed_by_name = fetch_existing_employee_map(client)
    employee_id_by_name = {name: row["id"] for name, row in refreshed_by_name.items()}
    required_names = set(df["성함"].astype(str).str.strip().tolist())
    missing_employee_ids = sorted([name for name in required_names if name not in employee_id_by_name])
    if missing_employee_ids:
        raise RuntimeError(
            f"직원 매핑 실패(이름 기준): {json.dumps(missing_employee_ids, ensure_ascii=False)}"
        )

    external_payload = build_external_news_upserts(df, employee_id_by_name)
    adaptive_upsert(client, "external_news_items", external_payload, on_conflict="id")

    print("보도자료 엑셀 업로드 완료")
    print(f"rows={len(df)}")
    print(f"unique_names={df['성함'].nunique()}")
    print(f"employees_upserted={len(employee_payload)}")
    print(f"external_news_items_upserted={len(external_payload)}")


if __name__ == "__main__":
    main()
