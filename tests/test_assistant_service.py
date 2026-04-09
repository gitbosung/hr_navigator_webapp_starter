"""services/assistant_service.py 단위 테스트."""

import os
from unittest.mock import patch

from services.assistant_service import (
    _rewrite_fallback,
    generate_assistant_reply,
    recommended_actions,
    rewrite_with_gpt,
)


def test_recommended_actions_not_empty():
    actions = recommended_actions()
    assert len(actions) >= 3
    assert all(isinstance(a, str) for a in actions)


def test_rewrite_fallback_draft():
    result = _rewrite_fallback("업무 개요 텍스트", "draft")
    assert "초안 가이드" in result
    assert "업무 개요 텍스트" in result


def test_rewrite_fallback_achievement():
    result = _rewrite_fallback("성과 텍스트", "achievement")
    assert "성과 전환 가이드" in result


def test_rewrite_fallback_gongjeok():
    result = _rewrite_fallback("공적 텍스트", "gongjeok")
    assert "공적조서 문체 가이드" in result


def test_rewrite_fallback_eval_summary():
    result = _rewrite_fallback("평가 텍스트", "eval_summary")
    assert "평가서 요약 가이드" in result


def test_rewrite_with_gpt_no_api_key(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "")
    result = rewrite_with_gpt("테스트 텍스트", "draft")
    assert "초안 가이드" in result


def test_generate_assistant_reply_fallback(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "")
    employee = {"name": "홍길동", "department": "경제정책국", "position": "사무관"}
    events = [{"title": "정책 점검", "start_date": "2024-01-01", "end_date": "2024-06-30"}]
    analysis = {"top_strengths": ["전략적 사고"], "insight": "테스트"}
    result = generate_assistant_reply("강점 분석해줘", employee, events, analysis)
    assert "홍길동" in result
