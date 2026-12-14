import pytest

from src.preprocessing.line_cleaner import clean_blank_lines


class TestBlankLineCleaner:
    @pytest.mark.parametrize(
        ("text", "expected"),
        [
            ("first\n\n\n\nsecond", "first\n\nsecond"),
            ("first\n \t \nsecond", "first\n\nsecond"),
            ("\n\nfirst\n\nsecond\n\n", "first\n\nsecond"),
        ],
    )
    def test_collapses_blank_lines_and_trims_document_edges(self, text, expected):
        assert clean_blank_lines(text) == expected

    def test_preserves_paragraph_separation(self):
        assert clean_blank_lines("first paragraph\n\nsecond paragraph") == (
            "first paragraph\n\nsecond paragraph"
        )

    def test_empty_and_whitespace_only_input(self):
        assert clean_blank_lines("") == ""
        assert clean_blank_lines(" \t\n \t") == ""
