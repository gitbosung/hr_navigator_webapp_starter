from __future__ import annotations

import logging
import os
from typing import Any

from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

MODEL_NAME = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
MAX_EVENT_CONTEXT = 5
FIXED_SENTENCE_COUNT = 4


def recommended_actions() -> list[str]:
    """챗봇 패널에 표시할 추천 액션 목록을 반환한다."""
    return [
        "공적조서용으로 정리해줘",
        "평가서용으로 요약해줘",
        "CV 영문 버전으로 바꿔줘",
        "내 강점 3개만 뽑아줘",
        "이 업무를 성과 중심으로 정리해줘",
    ]


def rewrite_with_gpt(
    text: str,
    mode: str,
    employee: dict[str, Any] | None = None,
) -> str:
    """이력 입력 어시스턴트의 AI 보조 버튼용 GPT 호출.

    mode 값에 따라 업무 개요 초안, 성과 중심 재작성, 공적조서 문체 변환,
    평가서 3줄 요약 등을 수행한다. API 키가 없으면 fallback 문자열을 반환.
    """
    instructions = {
        "draft": (
            "아래 업무 정보를 바탕으로 업무 개요 초안을 '정책 목적 → 수행 방식 → 결과' "
            "순서 3~4문장으로 작성하라. 공무원 실무 문체를 사용하라."
        ),
        "achievement": (
            "아래 내용을 성과 중심으로 다시 작성하라. "
            "각 문장을 '행동(Action) → 정량 결과(Result) → 조직 기여(Impact)' 구조로 바꾸고, "
            "수치나 개선율이 있으면 강조하라."
        ),
        "gongjeok": (
            "아래 내용을 공적조서 문체로 바꿔라. "
            "3인칭 객관식 서술(~하였음, ~에 기여함)을 사용하고, "
            "주어를 생략하지 마라. 공적 사실만 기술하라."
        ),
        "eval_summary": (
            "아래 내용을 근무성적평가서용 3줄 요약으로 작성하라. "
            "1줄: 주요 업무, 2줄: 핵심 성과, 3줄: 향후 발전 방향. "
            "간결하고 객관적인 문체를 사용하라."
        ),
    }
    system_msg = instructions.get(mode, instructions["draft"])

    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key:
        return _rewrite_fallback(text, mode)

    try:
        from openai import OpenAI

        client = OpenAI(api_key=api_key)
        name_hint = ""
        if employee:
            name_hint = f"\n[참고 직원: {employee.get('name', '')} / {employee.get('department', '')}]"
        response = client.chat.completions.create(
            model=MODEL_NAME,
            temperature=0.3,
            messages=[
                {"role": "system", "content": system_msg},
                {"role": "user", "content": text + name_hint},
            ],
        )
        return (response.choices[0].message.content or "").strip() or _rewrite_fallback(text, mode)
    except Exception:
        logger.exception("rewrite_with_gpt failed for mode=%s", mode)
        return _rewrite_fallback(text, mode)


def _rewrite_fallback(text: str, mode: str) -> str:
    """OpenAI 키가 없거나 호출 실패 시 규칙 기반 안내를 반환한다."""
    if mode == "draft":
        return f"[초안 가이드] 정책 목적, 수행 방식, 결과를 3문장으로 구성해 보세요.\n\n원문: {text}"
    if mode == "achievement":
        return f"[성과 전환 가이드] '행동 → 정량결과 → 조직 기여' 구조로 재작성해 보세요.\n\n원문: {text}"
    if mode == "gongjeok":
        return f"[공적조서 문체 가이드] 3인칭 객관식(~하였음, ~에 기여함)으로 전환해 보세요.\n\n원문: {text}"
    if mode == "eval_summary":
        return f"[평가서 요약 가이드] 주요업무 1줄, 성과 1줄, 향후계획 1줄로 정리해 보세요.\n\n원문: {text}"
    return text


def _fallback_rule_based_reply(
    prompt: str,
    employee: dict[str, Any],
    events: list[dict[str, Any]],
    analysis_result: dict[str, Any],
) -> str:
    name = employee.get("name", "사용자")
    top_strengths = analysis_result.get("top_strengths", [])[:3]
    strengths_text = ", ".join(top_strengths) if top_strengths else "강점 데이터 없음"

    if "영문" in prompt or "CV" in prompt:
        return (
            f"{name}'s profile can be summarized as: "
            f"policy execution, collaboration, and structured reporting. "
            "Use action verbs and quantified outcomes for each experience bullet. "
            "Information beyond the provided profile is not confirmed. "
            "Grounding: profile and top strengths in current context."
        )
    if "강점" in prompt:
        return (
            f"{name}님의 핵심 강점은 {strengths_text} 입니다. "
            "강점은 최근 분석 결과 기준으로 정리했습니다. "
            "세부 사례는 최근 경력 이벤트에서 함께 확인하세요. "
            "근거: top_strengths, insight."
        )
    if "평가서" in prompt:
        return (
            "최근 업무를 기준으로 주요 업무-성과-향후계획 순서로 정리하면 평가서 문체에 적합합니다. "
            "정량성과 수치를 앞에 배치해보세요. "
            "사실 확인이 어려운 내용은 작성 전 원문 기록을 검토하세요. "
            "근거: 최근경력이벤트."
        )

    latest = events[0] if events else {}
    return (
        f"{name}님 기준 답변입니다. 최근 업무는 '{latest.get('title', '데이터 없음')}'이며, "
        "성과 중심 문장으로 바꾸려면 '행동-결과-의미' 구조를 사용해 보세요. "
        "추가 사실은 제공된 데이터에서 확인되지 않습니다. "
        "근거: 최근경력이벤트 1건."
    )


def _build_context(employee: dict[str, Any], events: list[dict[str, Any]], analysis_result: dict[str, Any]) -> dict[str, Any]:
    safe_events: list[dict[str, str]] = []
    for row in events[:MAX_EVENT_CONTEXT]:
        safe_events.append(
            {
                "기간": f"{row.get('start_date', '-')} ~ {row.get('end_date', '-')}",
                "부서": str(row.get("department", "-")),
                "업무명": str(row.get("title", "-")),
                "업무요약": str(row.get("description", "-"))[:220],
            }
        )

    return {
        "직원정보": {
            "이름": str(employee.get("name", "-")),
            "부서": str(employee.get("department", "-")),
            "직급": str(employee.get("position", "-")),
            "한줄소개": str(employee.get("headline", "-")),
        },
        "강점요약": {
            "top_strengths": analysis_result.get("top_strengths", []),
            "insight": str(analysis_result.get("insight", "-")),
        },
        "최근경력이벤트": safe_events,
    }


def _generate_llm_reply(
    prompt: str,
    employee: dict[str, Any],
    events: list[dict[str, Any]],
    analysis_result: dict[str, Any],
) -> str | None:
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key:
        return None

    try:
        from openai import OpenAI
    except Exception:
        return None

    context = _build_context(employee, events, analysis_result)
    system_prompt = (
        "너는 재경부 HR Navigator의 업무도우미 챗봇이다. "
        "반드시 제공된 CONTEXT 안의 정보만 사용하고, 없는 사실은 추측하지 마라. "
        "기관명, 직위, 수치, 경력 사실을 임의로 만들어내지 마라. "
        "정보가 부족하면 '제공된 데이터에서 확인되지 않습니다.'라고 명시하라. "
        f"답변은 반드시 정확히 {FIXED_SENTENCE_COUNT}문장으로 작성하라. "
        "사용자가 영문 작성을 명시하면 영어로 답하고, 그 외에는 한국어로 답하라. "
        "마지막 1문장은 반드시 '근거:'로 시작해 참조한 CONTEXT 항목(예: 최근경력이벤트 1번, top_strengths)을 짧게 써라."
    )
    user_prompt = f"사용자 요청:\n{prompt}\n\nCONTEXT:\n{context}"

    try:
        client = OpenAI(api_key=api_key)
        response = client.chat.completions.create(
            model=MODEL_NAME,
            temperature=0.1,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )
        content = (response.choices[0].message.content or "").strip()
        return content or None
    except Exception:
        return None


def generate_assistant_reply(
    prompt: str,
    employee: dict[str, Any],
    events: list[dict[str, Any]],
    analysis_result: dict[str, Any],
) -> str:
    llm_reply = _generate_llm_reply(prompt, employee, events, analysis_result)
    if llm_reply:
        return llm_reply
    return _fallback_rule_based_reply(prompt, employee, events, analysis_result)
