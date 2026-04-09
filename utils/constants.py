from __future__ import annotations

from datetime import date

TASK_TYPES = [
    "정책기획",
    "보고자료 작성",
    "보도자료",
    "대외협의",
    "행사운영",
    "국회대응",
    "데이터분석",
    "기타",
]

ROLE_TYPES = ["주도", "공동수행", "지원"]

DOC_KIND_LABELS = {
    "gongjeok": "공적조서 초안",
    "evaluation": "근무성적평가서/성과면담결과 초안",
    "cv_ko": "CV 한글 버전",
    "cv_en": "CV 영문 버전",
}

DEFAULT_DOC_STYLE = ["기본", "간결", "성과 중심", "공식 문체"]


def today_iso() -> str:
    return date.today().isoformat()
