"""utils/constants.py 단위 테스트."""

from utils.constants import DOC_KIND_LABELS, ROLE_TYPES, TASK_TYPES, today_iso


def test_task_types_not_empty():
    assert len(TASK_TYPES) >= 5


def test_role_types_has_three():
    assert set(ROLE_TYPES) == {"주도", "공동수행", "지원"}


def test_doc_kind_labels_includes_cv_ko():
    assert "cv_ko" in DOC_KIND_LABELS
    assert "cv_en" in DOC_KIND_LABELS
    assert "gongjeok" in DOC_KIND_LABELS
    assert "evaluation" in DOC_KIND_LABELS


def test_today_iso_format():
    result = today_iso()
    assert len(result) == 10
    assert result.count("-") == 2
