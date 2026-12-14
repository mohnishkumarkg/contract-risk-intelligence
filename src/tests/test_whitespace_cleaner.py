import pytest

from src.preprocessing.whitespace_cleaner import normalize_whitespace


class TestWhitespaceCleaner:
    @pytest.mark.parametrize(
        ("text", "expected"),
        [
            ("one    two", "one two"),
            ("one\t\ttwo", "one two"),
            (" first \r\n second \r third ", "first \n second \n third"),
            ("one\u00a0two", "one\u00a0two"),
            (" \t  one two \t ", "one two"),
        ],
    )
    def test_normalizes_whitespace_forms(self, text, expected):
        assert normalize_whitespace(text) == expected

    def test_preserves_paragraph_boundaries(self):
        assert normalize_whitespace("first paragraph\n\nsecond paragraph") == (
            "first paragraph\n\nsecond paragraph"
        )

    def test_empty_input_is_empty(self):
        assert normalize_whitespace("") == ""
