from __future__ import annotations

import json
import os
from typing import Any

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

MODEL_NAME = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

DEMO_PROFILE_OVERRIDES: dict[str, dict[str, str]] = {
    "성지현": {
        "birth_date": "1994-05-17",
        "address": "세종특별자치시",
        "employment_period": "2014.02 ~ 현재",
        "confirm_date": "2026-03-26",
        "confirmer": "종합정책과장",
        "current_grade_date": "2022.12.03",
        "evaluation_date": "2026.03.26",
        "evaluator": "종합정책과장",
        "email": "jihyeon.seong@gov.kr",
        "phone": "+82-10-1000-1203",
        "address_en": "Sejong-si, Republic of Korea",
        "language_scores": "English: Intermediate (OPIc IH)",
    },
    "최인철": {
        "birth_date": "1992-09-21",
        "address": "세종특별자치시",
        "employment_period": "2013.03 ~ 현재",
        "confirm_date": "2026-03-26",
        "confirmer": "공급망대응담당관",
        "current_grade_date": "2024.11.09",
        "evaluation_date": "2026.03.26",
        "evaluator": "공급망대응담당관",
        "email": "incheol.choi@gov.kr",
        "phone": "+82-10-1000-1109",
        "address_en": "Sejong-si, Republic of Korea",
        "language_scores": "English: Intermediate (TOEIC 875)",
    },
    "김의택": {
        "birth_date": "1979-08-11",
        "address": "세종특별자치시",
        "employment_period": "2003.11 ~ 현재",
        "confirm_date": "2026-03-26",
        "confirmer": "혁신정책담당관",
        "current_grade_date": "2003.11.07",
        "evaluation_date": "2026.03.26",
        "evaluator": "혁신정책담당관",
        "email": "uitaek.kim@gov.kr",
        "phone": "+82-10-1000-0307",
        "address_en": "Sejong-si, Republic of Korea",
        "language_scores": "English: Working proficiency",
    },
}


def _event_brief(events: list[dict[str, Any]], limit: int = 5) -> list[dict[str, str]]:
    brief = []
    for row in events[:limit]:
        brief.append(
            {
                "period": f"{row.get('start_date', '')}~{row.get('end_date', '')}",
                "department": str(row.get("department", "")),
                "title": str(row.get("title", "")),
                "description": str(row.get("description", "")),
            }
        )
    return brief


def _notes_brief(notes: list[dict[str, Any]], limit: int = 5) -> list[str]:
    return [str(row.get("content", "")) for row in notes[:limit] if row.get("content")]


def _default_payload(doc_kind: str, employee: dict[str, Any], events: list[dict[str, Any]]) -> dict[str, Any]:
    name = employee.get("name", "")
    dept = employee.get("department", "")
    pos = employee.get("position", "")
    overrides = DEMO_PROFILE_OVERRIDES.get(name, {})
    if doc_kind == "gongjeok":
        return {
            "name": name,
            "birth_date": overrides.get("birth_date", ""),
            "department": dept,
            "position": pos,
            "grade": pos,
            "address": overrides.get("address", ""),
            "employment_period": overrides.get("employment_period", ""),
            "recommended_award": "",
            "recommended_rank": "",
            "summary_50": "주요 정책과제 실무를 주도하며 부처 협업 성과를 창출함.",
            "achievements_1000": "\n".join(
                [
                    f"- {row.get('start_date', '')}~{row.get('end_date', '')} {row.get('title', '')}: {row.get('description', '')}"
                    for row in events[:4]
                ]
            ),
            "confirm_date": overrides.get("confirm_date", ""),
            "confirmer": overrides.get("confirmer", ""),
        }
    if doc_kind == "evaluation":
        task_rows = []
        for row in events[:3]:
            task_rows.append({"task": row.get("title", ""), "weight": "", "result": row.get("description", "")})
        while len(task_rows) < 3:
            task_rows.append({"task": "", "weight": "", "result": ""})
        return {
            "name": name,
            "department": dept,
            "position": pos,
            "grade": pos,
            "current_grade_date": overrides.get("current_grade_date", ""),
            "evaluation_period": "2024.1.1. ~ 2024.6.30.",
            "responsibilities": "\n".join([f"- {row.get('title', '')}" for row in events[:3]]),
            "task_rows": task_rows,
            "strengths_performance": "업무 우선순위를 명확히 하여 과제를 안정적으로 달성함.",
            "strengths_competency": "대내외 협업 및 문서 작성의 정확도와 실행력이 높음.",
            "improvements": "중장기 과제의 정량 지표 설계를 보완할 필요가 있음.",
            "evaluation_date": overrides.get("evaluation_date", ""),
            "evaluator": overrides.get("evaluator", ""),
        }
    if doc_kind == "cv_ko":
        return {
            "name": name,
            "department": dept,
            "position": pos,
            "address": overrides.get("address", ""),
            "email": overrides.get("email", ""),
            "phone": overrides.get("phone", ""),
            "summary_ko": "주요 정책과제 실무를 수행하며 부처 간 협업 성과를 창출한 실무형 인재입니다.",
            "education_rows": [
                {"period": "", "school": "", "major": ""},
                {"period": "", "school": "", "major": ""},
            ],
            "experience_rows": [
                {
                    "period": f"{row.get('start_date', '')} ~ {row.get('end_date', '')}".strip(" ~"),
                    "organization": row.get("department", dept),
                    "role": row.get("title", ""),
                    "details": row.get("description", ""),
                }
                for row in events[:3]
            ],
            "skills_ko": "정책기획, 데이터분석, 대외협의, 보고자료 작성",
            "achievements_ko": "\n".join([str(row.get("description", "")) for row in events[:3]]),
            "language_scores": overrides.get("language_scores", "영어: 중급"),
        }
    return {
        "name_en": f"{name} (Romanized)",
        "email": overrides.get("email", ""),
        "phone": overrides.get("phone", ""),
        "address_en": overrides.get("address_en", ""),
        "summary_en": (
            "Public officer with policy planning and inter-agency coordination experience. "
            "Strong in structured reporting and stakeholder communication."
        ),
        "education_rows": [{"period": "", "school": "", "major": ""}, {"period": "", "school": "", "major": ""}],
        "experience_rows": [
            {
                "period": f"{row.get('start_date', '')} - {row.get('end_date', '')}".strip(" -"),
                "organization": row.get("department", dept),
                "role": row.get("title", ""),
                "details": row.get("description", ""),
            }
            for row in events[:3]
        ],
        "skills_en": "Policy planning, Data analysis, Stakeholder communication, Documentation",
        "achievements_en": "\n".join([str(row.get("description", "")) for row in events[:3]]),
        "language_scores": overrides.get("language_scores", "English: Working proficiency"),
    }


def _schema_description(doc_kind: str) -> str:
    if doc_kind == "gongjeok":
        return """
{
  "name": "string",
  "birth_date": "string",
  "department": "string",
  "position": "string",
  "grade": "string",
  "address": "string",
  "employment_period": "string",
  "recommended_award": "string",
  "recommended_rank": "string",
  "summary_50": "string (약 50자)",
  "achievements_1000": "string (1000자 이내, 문단 형태)",
  "confirm_date": "string",
  "confirmer": "string"
}
""".strip()
    if doc_kind == "evaluation":
        return """
{
  "name": "string",
  "department": "string",
  "position": "string",
  "grade": "string",
  "current_grade_date": "string",
  "evaluation_period": "string",
  "responsibilities": "string (줄바꿈 가능)",
  "task_rows": [
    {"task": "string", "weight": "string", "result": "string"},
    {"task": "string", "weight": "string", "result": "string"},
    {"task": "string", "weight": "string", "result": "string"}
  ],
  "strengths_performance": "string",
  "strengths_competency": "string",
  "improvements": "string",
  "evaluation_date": "string",
  "evaluator": "string"
}
""".strip()
    if doc_kind == "cv_ko":
        return """
{
  "name": "string",
  "department": "string",
  "position": "string",
  "address": "string",
  "email": "string",
  "phone": "string",
  "summary_ko": "string (한국어 경력 요약 2~3문장)",
  "education_rows": [
    {"period": "string", "school": "string", "major": "string"},
    {"period": "string", "school": "string", "major": "string"}
  ],
  "experience_rows": [
    {"period": "string", "organization": "string", "role": "string", "details": "string"},
    {"period": "string", "organization": "string", "role": "string", "details": "string"},
    {"period": "string", "organization": "string", "role": "string", "details": "string"}
  ],
  "skills_ko": "string (쉼표 구분)",
  "achievements_ko": "string (줄바꿈으로 구분)",
  "language_scores": "string"
}
""".strip()
    return """
{
  "name_en": "string",
  "email": "string",
  "phone": "string",
  "address_en": "string",
  "summary_en": "string (English)",
  "education_rows": [
    {"period": "string", "school": "string", "major": "string"},
    {"period": "string", "school": "string", "major": "string"}
  ],
  "experience_rows": [
    {"period": "string", "organization": "string", "role": "string", "details": "string"},
    {"period": "string", "organization": "string", "role": "string", "details": "string"},
    {"period": "string", "organization": "string", "role": "string", "details": "string"}
  ],
  "skills_en": "string (comma separated)",
  "achievements_en": "string (line-separated bullets, English)",
  "language_scores": "string"
}
""".strip()


def _build_prompt(
    doc_kind: str,
    employee: dict[str, Any],
    events: list[dict[str, Any]],
    notes: list[dict[str, Any]],
) -> str:
    return f"""
너는 한국 공무원 인사문서 작성 보조 AI다.
입력 정보에 맞춰 {doc_kind} 문서를 위한 JSON만 생성해라.

[규칙]
- 출력은 JSON 객체만 반환
- 알 수 없는 개인정보(이메일, 전화번호, 주소 등)는 빈 문자열로 둔다
- 근거 없는 과장 금지, 제공 경력 기반으로 작성
- doc_kind가 cv_en이면 반드시 자연스러운 영어로 작성
- doc_kind가 gongjeok이면 achievements_1000는 1000자 이내
- task_rows, education_rows, experience_rows는 요청된 길이를 맞춘다

[직원]
{json.dumps(employee, ensure_ascii=False)}

[경력요약]
{json.dumps(_event_brief(events), ensure_ascii=False)}

[메모]
{json.dumps(_notes_brief(notes), ensure_ascii=False)}

[반드시 맞출 스키마]
{_schema_description(doc_kind)}
""".strip()


def _strip_code_fence(text: str) -> str:
    cleaned = text.strip()
    if cleaned.startswith("```"):
        lines = cleaned.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        cleaned = "\n".join(lines).strip()
    return cleaned


def _extract_json_object(text: str) -> str:
    cleaned = _strip_code_fence(text)
    if cleaned.startswith("{") and cleaned.endswith("}"):
        return cleaned
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start != -1 and end != -1 and end > start:
        return cleaned[start : end + 1]
    return cleaned


def _is_empty(value: Any) -> bool:
    if value is None:
        return True
    if isinstance(value, str):
        return value.strip() == ""
    return False


def _merge_with_fallback(fallback: dict[str, Any], parsed: dict[str, Any]) -> dict[str, Any]:
    merged = dict(fallback)
    for key, value in parsed.items():
        if isinstance(value, list):
            merged[key] = value
            continue
        if isinstance(value, dict):
            base = merged.get(key, {})
            if isinstance(base, dict):
                nested = dict(base)
                nested.update(value)
                merged[key] = nested
            else:
                merged[key] = value
            continue
        if _is_empty(value) and key in merged:
            continue
        merged[key] = value
    return merged


def generate_doc_form_data_with_gpt(
    employee: dict[str, Any],
    events: list[dict[str, Any]],
    notes: list[dict[str, Any]],
    doc_kind: str,
) -> dict[str, Any]:
    """GPT를 사용해 문서 양식 데이터를 생성한다. API 키가 없으면 fallback 값을 반환."""
    fallback = _default_payload(doc_kind, employee, events)
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key:
        return fallback

    try:
        client = OpenAI(api_key=api_key)
        response = client.chat.completions.create(
            model=MODEL_NAME,
            temperature=0.4,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": "Return only valid JSON object."},
                {
                    "role": "user",
                    "content": _build_prompt(doc_kind=doc_kind, employee=employee, events=events, notes=notes),
                },
            ],
        )
        raw = response.choices[0].message.content or "{}"
        raw = _extract_json_object(raw)
        parsed = json.loads(raw)
        if not isinstance(parsed, dict):
            return fallback
        return _merge_with_fallback(fallback, parsed)
    except Exception:
        return fallback
