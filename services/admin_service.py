from __future__ import annotations

from typing import Any

from services.analysis_service import get_latest_analysis_result
from services.employee_service import get_career_events, get_employees
from services.recommendation_service import get_recommendations
from utils.org_loader import (
    get_org_filters_from_rows,
    infer_employee_org_assignment,
    load_org_rows,
)


def _position_to_rank(position: str | None) -> str:
    text = (position or "").strip()
    if "사무관" in text:
        return "4급"
    if "주무관" in text:
        return "5급"
    return "-"


def get_org_filters() -> tuple[list[str], dict[str, list[str]]]:
    org_rows = load_org_rows()
    return get_org_filters_from_rows(org_rows)


def get_department_members(silguk: str, gwa: str) -> list[dict[str, Any]]:
    org_rows = load_org_rows()
    _, unit_to_teams = get_org_filters_from_rows(org_rows)
    employees = [row for row in get_employees() if row["id"] != "hr_admin"]

    rows: list[dict[str, Any]] = []
    for employee in employees:
        assignment = infer_employee_org_assignment(employee, org_rows)
        if assignment.get("unit") != silguk:
            continue
        if assignment.get("team") != gwa:
            continue

        employee_id = employee.get("id")
        analysis = get_latest_analysis_result(employee_id)
        recommendations = get_recommendations(employee_id)
        events = get_career_events(employee_id)
        latest_event = events[0]["title"] if events else "-"
        rec_route = " > ".join([rec.get("title", "-") for rec in recommendations[:3]]) or "-"
        team_options = unit_to_teams.get(silguk, [])
        current_team = assignment.get("team", "-")
        previous_team = next((team for team in team_options if team != current_team), "-")

        rows.append(
            {
                "이름": employee.get("name", "-"),
                "직책": f"{current_team} 담당",
                "직급": _position_to_rank(employee.get("position")),
                "현 근무 소속": f"{silguk}/{current_team}",
                "직전 근무 소속": f"{silguk}/{previous_team}" if previous_team != "-" else "-",
                "강점": ", ".join(analysis.get("top_strengths", [])[:3]) or "-",
                "주요 성과": latest_event,
                "추천 보직 경로": rec_route,
            }
        )
    return rows
