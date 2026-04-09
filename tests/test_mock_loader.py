"""utils/mock_loader.py 단위 테스트."""

from unittest.mock import MagicMock

from utils.mock_loader import MOCK_DATA, bootstrap_mock_data


def test_mock_data_has_required_tables():
    required = [
        "employees",
        "employee_tags",
        "career_events",
        "analysis_results",
        "recommendations",
        "career_notes",
        "external_news_items",
        "generated_documents",
    ]
    for table in required:
        assert table in MOCK_DATA, f"MOCK_DATA에 '{table}' 테이블 누락"


def test_mock_data_employees_have_required_fields():
    for emp in MOCK_DATA["employees"]:
        assert "id" in emp
        assert "name" in emp
        assert "department" in emp


class _FakeSessionState(dict):
    """Streamlit session_state의 dot-access를 모방하는 dict."""

    def __getattr__(self, key):
        try:
            return self[key]
        except KeyError:
            raise AttributeError(key)

    def __setattr__(self, key, value):
        self[key] = value

    def __delattr__(self, key):
        try:
            del self[key]
        except KeyError:
            raise AttributeError(key)


def test_bootstrap_creates_session_state(monkeypatch):
    import streamlit as st

    mock_state = _FakeSessionState()
    monkeypatch.setattr(st, "session_state", mock_state)
    bootstrap_mock_data()
    assert "mock_db" in mock_state
    assert mock_state["mock_db"]["employees"] == MOCK_DATA["employees"]


def test_bootstrap_idempotent(monkeypatch):
    import streamlit as st

    mock_state = _FakeSessionState()
    monkeypatch.setattr(st, "session_state", mock_state)
    bootstrap_mock_data()
    first = id(mock_state["mock_db"])
    bootstrap_mock_data()
    assert id(mock_state["mock_db"]) == first
