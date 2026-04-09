"""Shared test fixtures."""

from __future__ import annotations

from copy import deepcopy

import pytest


SAMPLE_EMPLOYEE = {
    "id": "emp_test",
    "name": "테스트직원",
    "department": "경제정책국",
    "position": "사무관",
    "headline": "테스트용 프로필",
    "profile_image_url": "",
}

SAMPLE_CAREER_EVENT = {
    "id": "ev_test",
    "employee_id": "emp_test",
    "start_date": "2024-01-01",
    "end_date": "2024-06-30",
    "department": "경제정책국",
    "title": "정책 점검 TF 운영",
    "description": "주간 경제지표를 종합하고 대응 시나리오를 정리",
    "keywords": ["경제지표", "TF"],
    "task_type": "정책기획",
    "role_type": "주도",
    "source_type": "manual",
    "source_label": "이력 입력 어시스턴트",
    "user_confirmed": True,
}

SAMPLE_ANALYSIS = {
    "id": "an_test",
    "employee_id": "emp_test",
    "analyzed_at": "2026-03-20",
    "top_strengths": ["전략적 사고", "협업 조정", "정책 문서화"],
    "insight": "테스트 인사이트",
    "radar_scores": {
        "정책기획": 4.6,
        "분석력": 4.1,
        "협업": 4.4,
        "커뮤니케이션": 4.5,
        "실행력": 4.2,
    },
}


@pytest.fixture()
def sample_employee():
    return deepcopy(SAMPLE_EMPLOYEE)


@pytest.fixture()
def sample_events():
    return [deepcopy(SAMPLE_CAREER_EVENT)]


@pytest.fixture()
def sample_analysis():
    return deepcopy(SAMPLE_ANALYSIS)
