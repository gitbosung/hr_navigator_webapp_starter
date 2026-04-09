from __future__ import annotations

import csv
from pathlib import Path
from typing import Any


ORG_FILE_NAME = "재정경제부 직제.csv"
DEPT_ALIASES = {
    "국고국": "국고실",
}


def _read_csv_rows(path: Path) -> list[dict[str, str]]:
    for encoding in ("utf-8-sig", "cp949"):
        try:
            with path.open("r", encoding=encoding, newline="") as file:
                reader = csv.DictReader(file)
                return [dict(row) for row in reader]
        except UnicodeDecodeError:
            continue
    raise UnicodeDecodeError("org_loader", b"", 0, 1, "지원되지 않는 CSV 인코딩입니다.")


def _normalize(value: str | None) -> str:
    return (value or "").strip()


def normalize_department_name(value: str | None) -> str:
    dep = _normalize(value)
    return DEPT_ALIASES.get(dep, dep)


def load_org_rows() -> list[dict[str, str]]:
    root = Path(__file__).resolve().parents[1]
    path = root / ORG_FILE_NAME
    if not path.exists():
        return []

    rows = _read_csv_rows(path)
    normalized_rows: list[dict[str, str]] = []
    for row in rows:
        normalized_rows.append(
            {
                "차관": _normalize(row.get("차관")),
                "실": _normalize(row.get("실")),
                "국": _normalize(row.get("국")),
                "과": _normalize(row.get("과")),
            }
        )
    return normalized_rows


def row_unit(row: dict[str, str]) -> str:
    guk = normalize_department_name(row.get("국"))
    sil = normalize_department_name(row.get("실"))
    if guk.endswith("국"):
        return guk
    if sil:
        return sil
    return guk


def get_org_filters_from_rows(rows: list[dict[str, str]]) -> tuple[list[str], dict[str, list[str]]]:
    units = sorted({row_unit(row) for row in rows if row_unit(row)})
    unit_to_teams: dict[str, list[str]] = {}
    for unit in units:
        teams = sorted({row.get("과", "") for row in rows if row_unit(row) == unit and row.get("과")})
        unit_to_teams[unit] = teams
    return units, unit_to_teams


def infer_employee_org_assignment(employee: dict[str, Any], rows: list[dict[str, str]]) -> dict[str, str]:
    department = normalize_department_name(employee.get("department"))
    division = _normalize(employee.get("division"))

    candidates = [row for row in rows if row_unit(row) == department]
    if division:
        division_candidates = [row for row in candidates if row.get("과") == division]
        if division_candidates:
            selected = division_candidates[0]
        elif candidates:
            selected = candidates[0]
        else:
            selected = {}
    else:
        selected = candidates[0] if candidates else {}

    return {
        "unit": row_unit(selected) if selected else department,
        "team": selected.get("과", division) if selected else division,
        "office": selected.get("실", "") if selected else "",
        "bureau": selected.get("국", "") if selected else "",
    }
