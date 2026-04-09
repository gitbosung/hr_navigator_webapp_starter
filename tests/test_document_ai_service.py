"""services/document_ai_service.py 단위 테스트."""

import os
from unittest.mock import patch

from services.document_ai_service import (
    _default_payload,
    _strip_code_fence,
    _extract_json_object,
    _merge_with_fallback,
)


EMPLOYEE = {
    "name": "테스트",
    "department": "경제정책국",
    "position": "사무관",
}

EVENTS = [
    {
        "start_date": "2024-01-01",
        "end_date": "2024-06-30",
        "department": "경제정책국",
        "title": "정책 TF",
        "description": "테스트 업무",
    }
]


class TestDefaultPayload:
    def test_gongjeok_has_required_fields(self):
        result = _default_payload("gongjeok", EMPLOYEE, EVENTS)
        assert result["name"] == "테스트"
        assert "summary_50" in result
        assert "achievements_1000" in result

    def test_evaluation_has_task_rows(self):
        result = _default_payload("evaluation", EMPLOYEE, EVENTS)
        assert len(result["task_rows"]) == 3

    def test_cv_ko_has_skills_ko(self):
        result = _default_payload("cv_ko", EMPLOYEE, EVENTS)
        assert "skills_ko" in result
        assert "summary_ko" in result

    def test_cv_en_has_skills_en(self):
        result = _default_payload("cv_en", EMPLOYEE, EVENTS)
        assert "skills_en" in result
        assert "summary_en" in result


class TestStripCodeFence:
    def test_plain_json(self):
        assert _strip_code_fence('{"key": "val"}') == '{"key": "val"}'

    def test_fenced_json(self):
        text = '```json\n{"key": "val"}\n```'
        assert _strip_code_fence(text) == '{"key": "val"}'


class TestExtractJsonObject:
    def test_clean_json(self):
        assert _extract_json_object('{"a": 1}') == '{"a": 1}'

    def test_json_with_prefix(self):
        assert _extract_json_object('Here: {"a": 1}') == '{"a": 1}'


class TestMergeWithFallback:
    def test_parsed_overwrites_fallback(self):
        result = _merge_with_fallback({"a": "old"}, {"a": "new"})
        assert result["a"] == "new"

    def test_empty_parsed_keeps_fallback(self):
        result = _merge_with_fallback({"a": "keep"}, {"a": ""})
        assert result["a"] == "keep"

    def test_list_overwrites(self):
        result = _merge_with_fallback({"items": [1]}, {"items": [2, 3]})
        assert result["items"] == [2, 3]
