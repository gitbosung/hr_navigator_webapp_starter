"""utils/formatters.py 단위 테스트."""

from utils.formatters import chips, ensure_list, to_date_label


class TestToDateLabel:
    def test_valid_iso_date(self):
        assert to_date_label("2026-03-20") == "2026-03-20"

    def test_none_returns_dash(self):
        assert to_date_label(None) == "-"

    def test_empty_string_returns_dash(self):
        assert to_date_label("") == "-"

    def test_invalid_format_returned_as_is(self):
        assert to_date_label("not-a-date") == "not-a-date"


class TestChips:
    def test_empty_list(self):
        assert chips([]) == "-"

    def test_single_tag(self):
        assert chips(["정책기획"]) == "`#정책기획`"

    def test_multiple_tags(self):
        result = chips(["A", "B", "C"])
        assert "`#A`" in result
        assert "`#B`" in result
        assert "`#C`" in result


class TestEnsureList:
    def test_none_returns_empty(self):
        assert ensure_list(None) == []

    def test_list_returns_same(self):
        assert ensure_list([1, 2]) == [1, 2]

    def test_single_value_wrapped(self):
        assert ensure_list("hello") == ["hello"]
